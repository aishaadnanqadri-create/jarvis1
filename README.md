# JARVIS Desktop Assistant

JARVIS is a Windows desktop AI assistant inspired by Iron Man. It includes voice and text modes, app launching, weather lookup, system monitoring, and a modern GUI.

## Installation

1. Install Python 3.14.5 on Windows.
2. Open PowerShell and navigate to the project folder:
   ```powershell
   cd c:\Users\DELTA\Desktop\jarvis
   ```
3. Create a virtual environment:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
4. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```

## VS Code Instructions

1. Open the `jarvis` folder in VS Code.
2. Select the Python interpreter from the `.venv` environment.
3. Open `main.py` and press `F5` to run, or run with the integrated terminal:
   ```powershell
   python main.py
   ```

## Run Instructions

- Run `python main.py` from the `jarvis` folder.
- Speak the wake word `Jarvis` to enable voice commands.
- Say `sleep`, `good night`, or `go to sleep` to put JARVIS in sleep mode.
- Say `Jarvis` again to wake the assistant.
- Use the command entry field for text commands.
- Open the settings panel to manage voice mode, wake word, and dark theme.

## Features

- Wake word: `Jarvis`
- Natural voice output with Windows voice synthesis
- Text and voice command support
- Open Notepad, Calculator, Paint, VS Code, Chrome
- Open Google, YouTube, Facebook, Instagram, ChatGPT
- Time, date, weather, CPU, RAM, battery status
- AI chat mode with conversation memory
- Command history view
- Dark futuristic GUI with animated startup screen
- Error handling and logging
- Modular architecture
