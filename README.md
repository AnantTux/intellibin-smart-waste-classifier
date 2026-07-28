# IntelliBin — Smart Waste Classification

IntelliBin is a software-only waste classification application. Upload an
image and the trained model classifies it as:

- Cardboard
- Glass
- Metal
- Paper
- Plastic
- Trash

The model and web application run locally on your computer. No Raspberry Pi,
sensors, motors, or cloud inference service are required.

## Model performance

- Test accuracy: **87.27%**
- Architecture: **MobileNetV2 transfer learning**
- Output classes: **6**

## Requirements

- Git
- 64-bit Python 3.11
- A modern web browser
- Approximately 1 GB of free disk space for Python, TensorFlow, and the project

The public repository already includes the trained model and label file, so
model training is not required to run the application.

## Installation

The project can be installed in any folder. You do **not** need a
`D:\Project (EPICS)` directory.

### Windows — PowerShell

Clone the repository:

```powershell
git clone https://github.com/AnantTux/intellibin-smart-waste-classifier.git
cd intellibin-smart-waste-classifier
```

Create and activate a virtual environment:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\.venv\Scripts\Activate.ps1
```

Install the dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### macOS or Linux

Clone the repository:

```bash
git clone https://github.com/AnantTux/intellibin-smart-waste-classifier.git
cd intellibin-smart-waste-classifier
```

Create and activate a virtual environment:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
```

Install the dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Run the application

With the virtual environment activated, run:

```bash
python app.py
```

Wait until the terminal displays:

```text
Running on http://127.0.0.1:5000
```

Open <http://127.0.0.1:5000> in a browser.

Keep the terminal open while using IntelliBin. Press `Ctrl+C` in the terminal
to stop the application.

### Start it again later

Open a terminal inside the cloned repository and activate the environment
again.

Windows:

```powershell
.\.venv\Scripts\Activate.ps1
python app.py
```

macOS or Linux:

```bash
source .venv/bin/activate
python app.py
```

Windows users can alternatively run:

```powershell
.\start_intellibin.ps1
```

## Using IntelliBin

1. Select or drag a JPG, PNG, or WebP image into the upload area.
2. Click **Run Classification**.
3. Review the detected category, confidence, class probabilities, and disposal
   guidance.
4. If the result is wrong, select the correct category and click
   **Save Correction**.

Corrected images are saved locally under `feedback_dataset/<category>/`. This
folder is excluded from Git and is not uploaded to GitHub. Corrections form a
private feedback dataset for future retraining; they do not immediately modify
the active model.

## Project structure

```text
app.py                          Flask server and prediction API
templates/index.html            Web interface
intellibin_final.keras          Public trained Keras model
intellibin_model.tflite         Public TensorFlow Lite export
labels.txt                      Model output labels
requirements.txt                Python dependencies
start_intellibin.ps1            Optional Windows launcher
Waste_management - BackEnd Improved.ipynb
                                Training and evaluation notebook
models/legacy_cnn/              Original CNN notebook
feedback_dataset/               Private local correction images
useless/                        Private local archive
```

## Privacy

The public repository contains the application, model, labels, and training
notebooks. The `.gitignore` file prevents these local materials from being
committed:

- Feedback images
- Reports and signatures
- Archived submission files
- Virtual environments
- Credentials, keys, and environment files

Always review `git status` before committing or pushing changes.

## Troubleshooting

### `python`, `python3.11`, or `py` is not recognized

Install 64-bit Python 3.11. On Windows, enable **Add Python to PATH** during
installation. On macOS or Linux, use the Python 3.11 command provided by your
package manager.

### Virtual environment cannot be activated on Windows

Run:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\.venv\Scripts\Activate.ps1
```

This execution-policy change applies only to the current PowerShell window.

### Address already in use

Another copy of IntelliBin may already be running. Open
<http://127.0.0.1:5000> or stop the existing process with `Ctrl+C`.

### Model not found

Confirm these files are present beside `app.py`:

```text
intellibin_final.keras
labels.txt
```

If they are missing, run:

```bash
git pull
```

### First prediction is slow

TensorFlow initializes the model during the first request. Later predictions
should be faster.

## Repository

<https://github.com/AnantTux/intellibin-smart-waste-classifier>
