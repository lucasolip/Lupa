
# Lupa ⎯ Semantic search image gallery

![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux-lightgrey)
![License](https://img.shields.io/badge/license-PolyForm%20Noncommercial-blue)
![Release](https://img.shields.io/github/v/release/lucasolip/Lupa)
![Downloads](https://img.shields.io/github/downloads/lucasolip/Lupa/total)

<img src="icon.png" alt="drawing" width="200"/>

Lupa is a free image gallery for Windows and Linux with a focus on natural language search and local computing.

<img src="Lupa.gif" alt="Lupa user interface, searching for a photo with natural language" width="640"/>

## Features

- Everything runs completely locally: photos never leave your computer
- Use natural language to look for photos on your drive
- Face detection and encoding
- Automatic face grouping to assist naming
- Modern UI designed with Qt. No local web servers. No docker containers

## Downloads

You can download and install the program directly from the links below:
- [Windows x64 Installer (.exe)](https://github.com/lucasolip/Lupa/releases/download/v1.0.1/Lupa_v1.0.1_Windows_x64_Setup.exe)
- [Windows x64 Portable (.zip)](https://github.com/lucasolip/Lupa/releases/download/v1.0.1/Lupa_v1.0.1_Windows_x64_Portable.zip)
- [Linux x64 Portable (.tar.xz)](https://github.com/lucasolip/Lupa/releases/download/v1.0.1/Lupa_v1.0.1_Linux_x64_Portable.tar.xz)

You can also visit the [Releases page](https://github.com/lucasolip/Lupa/releases/latest) or [build it from source](#building-from-source).

## Requirements

- Windows 10/11, or Linux (x64)
- Works on CPU-only machines, though encoding is noticeably faster with a GPU
- Windows GPU acceleration via DirectML. Linux acceleration depends on your 
  onnxruntime build (see [Building from Source](#building-from-source))

Not tested on Windows versions prior to Windows 10. Tested in Ubuntu and Linux Mint with glibc 2.38.

## Usage

1. Point Lupa at the folder you want to index.
2. Lupa encodes your photos and detected faces in the background. You can search photos that have already been encoded while the rest are still processing.
3. Detected faces are automatically grouped by similarity. You'll need to name each group once so you can search "photos of [name]" later.
4. Search using natural language, e.g. "dog on the beach" or "birthday cake".

## Building from Source

To build the binaries from source we will use venv. You will need to have Python installed. You will need to clone the repo and install dependencies by running:

```bash
git clone https://github.com/lucasolip/Lupa.git
cd Lupa
python -m venv Lupa_env
cd ./Lupa_env/Scripts
activate
cd ../..
pip install -r requirements.txt
pip install --force-reinstall onnxruntime-directml
nuitka src/main.py
```

Or for Linux, clone and change directory as above and then run:
```bash
python -m venv Lupa_env
source ./Lupa_env/bin/activate
pip install -r requirements.txt
pip install --force-reinstall onnxruntime-gpu
nuitka src/main.py
```

An executable file will be generated under _/bin/main.dist_.

**_Note_**: If building for Linux change the ```onnxruntime``` library in _requirements.txt_ from directml to the version that better suits your hardware. DirectML is an acceleration library for Windows DirectX only and ```onnxruntime-gpu``` depends on the availability of a CUDA GPU. 

InsightFace pulls as a dependency a standard non-accelerated onnxruntime version, overwriting any other build we downloaded before. We ```force-reinstall``` to restore GPU acceleration.

### Exporting SigLip2

To deploy the semantic encoder model you will first need to install ```torch``` and ```transformers``` libraries to download the model from HuggingFace. Then, we will convert it to ONNX format for deployment. Install  ```optimum```, ```onnxruntime``` and then run the included command line tool to convert the model from torch to ONNX:

```bash
conda install torch transformers onnxruntime optimum
optimum-cli export onnx --model google/siglip2-base-patch16-224 models/
```

The ONNX model, along with the tokenizer and config files will be generated under the models folder.

## Privacy

Lupa bundles all deep learning models (SigLip2 for semantic search, InsightFace models for face recognition) directly in the installer: This is why the download is a few GB. There's no first-run download and no external calls: everything runs offline from the moment you install it.

Face embeddings and photo metadata are stored locally in a LanceDB database on your machine and never leave your computer.

## Future work

### Features
- [ ] Implement search by metadata (by filename, date, location...)
- [ ] Find repeated photos
- [ ] Move photos between folders
- [ ] Allow the user to use different encoding models
### Optimization
- [ ] Remove insightface dependency
- [ ] Parallelize disk image loading while encoding
- [ ] Implement paging and lazy loading for huge folders

## License

Lupa is licensed under the [PolyForm Noncommercial License 1.0.0](LICENSE).
You're free to use, modify, and share it for any non-commercial purpose.
Personal use, research, hobby projects, and use by nonprofits or educational
institutions are all explicitly covered. Commercial use is not permitted.

This restriction exists primarily because Lupa bundles the Buffalo_L face
recognition model (via [InsightFace](https://github.com/deepinsight/insightface)),
which is itself licensed for non-commercial research use only by its authors,
independent of Lupa's own license. SigLip2 (Apache 2.0) carries no such
restriction.