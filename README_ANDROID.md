# JARVIS Android Build and Install Guide

This guide describes how to build the Android APK for JARVIS using Kivy + Buildozer.

## Requirements

- Linux environment (recommended) or WSL2 on Windows
- Python 3.10+
- Buildozer
- Android SDK, NDK, and platform tools
- Java JDK 8 or 11

## Install Buildozer

```bash
pip install buildozer
```

## Set up Android SDK and NDK

If using Ubuntu/Debian:

```bash
sudo apt update
sudo apt install -y python3-pip buildozer openjdk-11-jdk git
```

Install SDK tools if not provided by your distro:

```bash
sudo apt install -y android-sdk android-sdk-platform-tools android-sdk-build-tools
```

## Build the APK

1. Open a terminal in the project root:

```bash
cd /mnt/c/Users/DELTA/Documents/jarvis
```

2. Initialize Buildozer (if not already done):

```bash
buildozer init
```

3. Replace or merge the generated `buildozer.spec` with the provided one.

4. Build the debug APK:

```bash
buildozer android debug
```

5. If dependencies are missing, install them in the build environment.

## Install on Android device

1. Enable Developer Options and USB debugging on your phone.
2. Connect the phone via USB.
3. Run:

```bash
buildozer android deploy run
```

## Run the app

Open the installed JARVIS app on your phone.

## Notes

- The Android app uses Kivy for UI and Plyer for device APIs.
- Voice input and output require Plyer speech and TTS support.
- The Windows desktop version remains unchanged and can still be launched with `python main.py` or your existing executable.
