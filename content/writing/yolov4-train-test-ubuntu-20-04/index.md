---
title: "Object Detection YOLOv4: How to train and test YOLOv4 on Ubuntu Linux 20.04"
description: "Installing Darknet's prerequisites on a fresh Ubuntu 20.04 (CMake, CUDA, cuDNN, OpenCV, OpenMP), building YOLOv4 for CPU or GPU, and testing it on an image and a video with the pretrained COCO weights."
date: 2021-01-19
tags: ["darknet", "deep-learning", "yolo", "computer-vision", "object-detection"]
ShowToc: false
cover:
  image: "cover.webp"
  alt: "YOLO and Darknet artwork above a street photo in which people, a skateboard and a dog are marked with labelled detection boxes"
  caption: "YOLOv4 — Darknet"
  relative: true
---

*Originally published in [Geek Culture](https://medium.com/geekculture/object-detection-yolov4-how-to-train-and-test-yolov4-on-ubuntu-linux-20-04-50f1d3b4e4f1) on Medium on 19 January 2021.*

Hello folks, in today's story we will learn about how to run [Darknet](https://github.com/AlexeyAB/darknet) aka YOLOv4 repository on your Linux machine.

The first step in building/installing YOLO v4 on Ubuntu is installing its dependencies. Here I am assuming that you have a freshly installed Ubuntu 20.04 installation which is only having default installed packages.

## Installing YOLO Prerequisites

Here are the important prerequisites of YOLO.

We can run YOLO either in **CPU** or run with **GPU** acceleration. In order to do GPU acceleration, you may need a good NVIDIA based graphics card with [CUDA cores](https://www.lifewire.com/what-is-nvidia-cuda-834095).

Use the following command to install the prerequisites, you can find the explanation of each one after that.

- **CMake >= 3.8**
- **CUDA 10.1 (For GPU)**
- **OpenCV >= 2.4 (For CPU and GPU)**
- **cuDNN >= 7.x for CUDA 10.1 (for GPU)**
- **OpenMP (for CPU)**
- **Other Dependencies: make, git, g++**

### CMake >= 3.8 (for modern CUDA support)(CPU and GPU)

![CMake: blog.kitware.com](fig-02.webp)

*CMake: [blog.kitware.com](https://blog.kitware.com/kitware-increases-android-support-in-cmake-3-7/)*

The Ubuntu 20.04 is having CMake version 3.16, we can install this using apt package manager.

Installing CMake in Ubuntu 20.04

```bash
sudo apt install cmake
```

For checking your CMake version, you can use the following command

```bash
cmake --version
```

It will give you following output.

![cmake version](fig-03.webp)

*cmake version*

### CUDA 10.1 (For GPU)

![nvidia cuda toolkit](fig-04.webp)

*nvidia cuda toolkit*

You can install CUDA if you have a GPU from NVIDIA, adding GPU for YOLO will speed up the object detection process.

CUDA is a parallel computing platform and application programming interface model created by Nvidia. It allows software developers and software engineers to use a CUDA-enabled graphics processing unit for general purpose processing.

Here are the tutorials to install CUDA 10 on Ubuntu.

[**Download and install CUDA 10 Toolkit**](https://developer.nvidia.com/cuda-toolkit-archive)

[How to install CUDA on Ubuntu 20.04 Focal Fossa Linux](https://linuxconfig.org/how-to-install-cuda-on-ubuntu-20-04-focal-fossa-linux)

For checking your Cuda toolkit version, you can use the following command

```bash
nvcc --version
```

It will give you following output.

![cuda toolkit version](fig-05.webp)

*cuda toolkit version*

### [OpenCV](https://opencv.org/)>= 2.4 (For CPU and GPU)

![opencv](fig-06.webp)

*opencv*

[OpenCV](https://opencv.org/)is a library of programming functions mainly aimed at real-time computer vision. Originally developed by Intel, it was later supported by Willow Garage then Itseez. The library is cross-platform and free for use under the open-source BSD license.

> **Note**: *The OpenCV is an optional install YOLO, but if you install it, you will get a window system to display the output image from YOLO detection. Otherwise, the output image from YOLO will be saved as an image file. I have enabled OpenCV for this tutorial so that you can see the output of YOLO in a window.*

You can install OpenCV in Ubuntu using the **apt** package manager or using compiling the source code.

**Installing OpenCV using package manager**

Here is the command to quickly install OpenCV and its Python extension using the apt package manager.

```bash
sudo apt install libopencv-dev python3-opencv
```

**Installing OpenCV using source compilation**

If you want to customize your OpenCV installation, you can try the source compilation.

[Install OpenCV in Ubuntu](http://www.codebind.com/linux-tutorials/install-opencv-ubuntu-18-04-lts-c-cpp-linux/)

After installing OpenCV, you can find the existing version of OpenCV using the following command

```bash
opencv_version
```

### cuDNN >= 7.x for CUDA 10.1 (for GPU)

![cuDNN](fig-07.webp)

*cuDNN*

The NVIDIA CUDA® Deep Neural Network library (cuDNN) is a GPU-accelerated library of primitives for deep neural networks. cuDNN provides highly tuned implementations for standard routines such as forward and backward convolution, pooling, normalization, and activation layers.

Here is the installation procedure for cuDNN.

[Installing cuDNN On Linux](https://docs.nvidia.com/deeplearning/sdk/cudnn-archived/cudnn_741/cudnn-install/index.html)

### OpenMP (for CPU)

[**OpenMP**](https://www.openmp.org/)**uses** a portable, scalable model that gives programmers a simple and flexible interface for developing parallel applications for platforms ranging from the standard desktop computer to the supercomputer.

Here is the command to install OpenMP in Ubuntu 20.04

```bash
sudo apt install libomp-dev
```

### Other Dependencies (For CPU and GPU)

Here are other dependencies used for CPU and GPU configuration.

```bash
sudo apt install make git g++
```

## Downloading YOLO v4

You can download the YOLO v4 using following command

```bash
git clone https://github.com/AlexeyAB/darknet
```

[Yolo v4 Github](https://github.com/AlexeyAB/darknet)

## Building YOLO v4

You can build the YOLO v4 using Make and CMake command.

**Building YOLO v4 using Make**

Switch to the **darknet** folder after download. Open the *Makefile* in the *darknet* folder. You can see some of the variables at the beginning of the *Makefile*. If you want to compile darknet for CPU, you can use the following flags.

![Makefile](fig-08.webp)

*Makefile*

**For CPU build**

Set **AVX=1** and **OPENMP=1** to speedup on CPU (if an error occurs then set AVX=0), \
Set **LIBSO=1 will create the shared library of the** darknet, ‘*libdarknet.so*‘, which is used to interface darknet and **Python**.

```makefile
GPU=0
CUDNN=0
CUDNN_HALF=0
OPENCV=1
AVX=1
OPENMP=1
LIBSO=1  
```

**For GPU build**

set **GPU=1** and **CUDNN=1** to speedup on GPU

set **CUDNN_HALF=1** to further speedup 3 x times (Mixed-precision on Tensor Cores) GPU: Volta, Xavier, Turing and higher

```makefile
GPU=1
CUDNN=1
CUDNN_HALF=1
OPENCV=1
AVX=0
OPENMP=0
LIBSO=1  
```

After doing these changes, just execute the following command from the **darknet** folder.

```bash
make
```

If everything works fine, you may get an output as shown below.

![darknet build](fig-09.webp)

*darknet build*

After build, you can able find *darknet* and *libdarknet.so* in the build path.

![build files](fig-10.webp)

*build files*

**Building YOLO v4 using CMake**

You can build darknet using CMake build. Just follow the commands below in order to build from CMake.

**Note**: The commands should be executed from inside the **darknet** folder.

```bash
mkdir build_release
cd build_release
cmake ..
make
```

If the build is successful, it will create the following files inside the **build_release** folder.

1. darknet
2. libdark.so

After building those files, copy the *darknet* and *libdark.so* from the **build_release folder** to the **darknet** folder. You also have to rename

*libdark.so* -> *libdarknet.so*

to test the darknet Python scripts.

## Testing YOLO v4

After building YOLO, let’s test the working of YOLO v4. To test the darknet, first, we have to download a pre-trained model. The following model is trained for the [MS COCO dataset](http://cocodataset.org/#home).

[Download YOLO v4 Model](https://drive.google.com/file/d/1cewMfusmPjYWbrnuJRuKhPMwRe_b9PaT/view)

After downloading the *yolov4.weights*, copy to the **darknet** folder. Now make sure that **you have the** following files in the **darknet** folder.

![4 weight file for MS CoCo Dataset](fig-11.webp)

*4 weight file for MS CoCo Dataset*

Now open a terminal from the darknet folder by right-clicking on the folder and execute the following commands.

## Testing YOLO v4 in a single image

The command below is for running YOLO in a single image. Both of the commands mentioned below do the same functions. The first one is for detection from one image, the second one is for multiple use cases, for eg. detection from video and webcam.

```text
Version #1
```

```bash
./darknet detect cfg/yolov4.cfg yolov4.weights data/person.jpg
```

```bash
Version #2
 
./darknet detector test cfg/coco.data cfg/yolov4.cfg yolov4.weights data/person.jpg -i 0 -thresh 0.25
```

![darknet in action](fig-12.webp)

*darknet in action*

The *darknet* is the executable that we are getting when we build the darknet source code. Using this executable we can directly perform object detection in an image, video, camera, and network video stream.

Here *yolov4.weights* is the pre-trained model, *cfg/yolov4.cfg* is the configuration file of the model. The *data/person.jpg* is the input image of the model.

The 2nd command is providing the configuration file of COCO dataset ***cfg/coco.d*ata**, the ‘***i=0***‘ mentioning the GPU number, and ‘***thresh***‘ is the threshold of detection. The accuracy of the detection will vary if you vary this value. By default, YOLO only displays objects detected with a confidence of .25 or higher.

You may get following output if everything is successful

![successfull yolov4 test](fig-13.webp)

*successfull yolov4 test*

You can able to see the confidence of detection from the terminal.

Instead **of *data/person.jpg*,** you can try with \
***data/eagle.jpg*** \
***data/dog.jpg***\
***data/person.jpg***\
***data/horses.jpg***

## Testing YOLO v4 in a Video

Download a test video from the following link

[Download Video Sample](https://drive.google.com/file/d/1w4emvTuxVhDWUGsQ6uwWPXhjL74sxOIJ/view)

Copy the test video *test50.mp4* into the darknet folder, and test YOLO in a video using the following command.

```bash
./darknet detector demo cfg/coco.data cfg/yolov4.cfg yolov4.weights test50.mp4 -i 0 -thresh 0.25
```

You may get an output as shown below.

![sample](fig-14.webp)

*sample*

So that was it for this story, in the next story we will learn how to train custom YOLOv4 object detector. See you in the next story.

To see my work you can follow me on G[ithub](http://github.com/irdanish11) & [Medium](https://irdanish.medium.com/).
