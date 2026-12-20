
import lancedb
from lancedb.pydantic import LanceModel, Vector

from sklearn.cluster import DBSCAN
import numpy as np
import pyarrow

# Database schemas 

class ImageTable(LanceModel):
    path:   str
    vector: Vector(768)
    people: list[str]


class FaceTable(LanceModel):
    face_id:     str
    image_path:  str
    bbox:        str   # JSON: [top, right, bottom, left]
    person_name: str
    cluster_id:  str
    vector:      Vector(512)


class VectorDatabase:
    DELETE_BATCH_SIZE = 5000

    def __init__(self):
        self.db : lancedb.DBConnection = lancedb.connect("./.lancedb")
        try:
            self.table = self.db.open_table("images")
        except Exception:
            self.table = self.db.create_table("images", schema=ImageTable)
        try:
            self.face_table = self.db.open_table("faces")
        except Exception:
            self.face_table = self.db.create_table("faces", schema=FaceTable)
        self.cluster_cache: dict[str, list[str]] | None = None
        self.cluster_cache_key: tuple | None = None
    
    def get_clustered_faces(self, distance_threshold: float = 0.5, min_samples: int = 2, valid_paths: frozenset = None):
        cache_key = (distance_threshold, min_samples, self.face_table.version, valid_paths)
        if self.cluster_cache is not None and self.cluster_cache_key == cache_key:
            return self.cluster_cache

        arrow_table = (
            self.face_table.search()
            .select(["face_id", "vector", "person_name", "image_path"])
            .where("bbox != '[]'")
            .to_arrow()
        )
        
        if arrow_table.num_rows == 0:
            return {}
        
        if valid_paths is not None:
            mask = [p in valid_paths for p in arrow_table["image_path"].to_pylist()]
            arrow_table = arrow_table.filter(mask)

        ids = arrow_table["face_id"].to_pylist()
        names = arrow_table["person_name"].to_pylist()
        embeddings = np.stack(arrow_table["vector"].to_numpy())

        label_map: dict[str, str] = {ids[i]: name for i, name in enumerate(names) if name}

        unnamed_indices = [i for i, n in enumerate(names) if not n]
        if len(unnamed_indices) >= min_samples:
            labels = DBSCAN(eps=distance_threshold, min_samples=min_samples, metric="cosine") \
                        .fit(embeddings[unnamed_indices]).labels_
            label_map |= {ids[i]: str(label) for i, label in zip(unnamed_indices, labels)}
        else:
            label_map |= {ids[i]: "-1" for i in unnamed_indices}

        self.face_table.merge_insert("face_id").when_matched_update_all().execute(
            pyarrow.table({
                "face_id":    list(label_map.keys()),
                "cluster_id": list(label_map.values()),
            })
        )

        clusters: dict[str, list[str]] = {}
        for face_id, label in label_map.items():
            if label != "-1":
                clusters.setdefault(label, []).append(face_id)

        self.cluster_cache = clusters
        self.cluster_cache_key = (distance_threshold, min_samples, self.face_table.version)
        return clusters
    
    def get_distinct(self, table : lancedb.table, field : str):
        values = table.search().select([field]).to_arrow().column(field).unique()
        return {value.as_py() for value in values}
    
    def get_faces_from_ids(self, face_ids : list[str]):
        query = f"face_id = '{list(face_ids)[0]}'" if len(face_ids) == 1 else f"face_id in {tuple(face_ids)}"
        return self.face_table.search().where(f"{query} and bbox != '[]'").to_list()

    def get_faces_from_cluster(self, cluster_id : str):
        return self.face_table.search().where(f"cluster_id = '{cluster_id}' and bbox != '[]'").to_list()

    def get_faces_from_name(self, name : str):
        return self.face_table.search().where(f"person_name = '{name}' and bbox != '[]'").to_list()

    def merge_to_table(self, table : lancedb.table, key : str, batch : list[dict]):
        table.merge_insert(key) \
        .when_matched_update_all() \
        .when_not_matched_insert_all() \
        .execute(batch)

    def clear_database(self):
        self.db.drop_table("images")
        self.db.drop_table("faces")
        self.table = self.db.create_table("images", schema=ImageTable)
        self.face_table = self.db.create_table("faces", schema=FaceTable)

    def write_person_name(self, face_ids: list[str], name: str):
        ids_query = ",".join(f"'{fid}'" for fid in face_ids)

        name = name.lower()
        face_updates = [{"face_id": fid, "person_name": name} for fid in face_ids]

        # Update FaceTable
        self.face_table.merge_insert("face_id") \
            .when_matched_update_all() \
            .execute(face_updates)
        
        # Update ImageTable appending new name to each image list of people
        faces = self.face_table.search().where(f"face_id IN ({ids_query})").to_list()
        image_paths = {face["image_path"] for face in faces}
        paths_query = ",".join(f"'{p}'" for p in image_paths)

        affected_rows = (
            self.table.search()
            .select(["path", "people"])
            .where(f"path IN ({paths_query})")
            .to_list()
        )

        updates = [
            {"path": row["path"], "people": sorted(set(row["people"] or []) | {name})}
            for row in affected_rows
        ]

        self.table.merge_insert("path")\
            .when_matched_update_all()\
            .execute(updates)
    
    def remove_images(self, paths: list[str]):
        for start in range(0, len(paths), self.DELETE_BATCH_SIZE):
            batch = paths[start:start + self.DELETE_BATCH_SIZE]
            escaped_paths = [path.replace("'", "''") for path in batch]
            paths_query = ",".join(f"'{path}'" for path in escaped_paths)
            self.table.delete(where=f"path IN ({paths_query})")
            self.face_table.delete(where=f"image_path IN ({paths_query})")