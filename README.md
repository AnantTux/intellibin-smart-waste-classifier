# IntelliBin — Smart Waste Classification

IntelliBin is a local web application that classifies a waste image as:

- Cardboard
- Glass
- Metal
- Paper
- Plastic
- Trash

The application runs completely on the PC using the trained
`intellibin_final.keras` model. No hardware or cloud inference service is
required.

## Requirements

- Windows 10 or Windows 11
- 64-bit Python 3.11
- The trained model file: `intellibin_final.keras`
- The class-label file: `labels.txt`

## First-time setup

Open PowerShell and run:

```powershell
cd "D:\Project (EPICS)"

python -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell prevents virtual-environment activation, run:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\.venv\Scripts\Activate.ps1
```

The execution-policy change applies only to the current PowerShell window.

## Run the project

Open PowerShell and run:

```powershell
cd "D:\Project (EPICS)"
.\.venv\Scripts\Activate.ps1
python app.py
```

Wait until the terminal displays:

```text
Running on http://127.0.0.1:5000
```

Open this address in a web browser:

<http://127.0.0.1:5000>

Keep the PowerShell window open while using the application.

## Stop the application

Return to the PowerShell window and press:

```text
Ctrl+C
```

## Alternative startup command

The included PowerShell launcher can also start the application:

```powershell
cd "D:\Project (EPICS)"
.\start_intellibin.ps1
```

## How to use the application

1. Select or drag a JPG, PNG, or WebP image into the upload area.
2. Click **Run Classification**.
3. Review the detected category, confidence score, class probabilities, and
   disposal guidance.
4. If the result is wrong, choose the correct category under
   **Is this prediction wrong?** and click **Save Correction**.

Corrections are stored locally under `feedback_dataset/<category>/`. They do
not change the active model immediately; they form a reviewed dataset for the
next retraining cycle.

## Important project files

```text
app.py                          Local Flask server and prediction API
templates/index.html            IntelliBin web interface
intellibin_final.keras          Trained Keras model
intellibin_model.tflite         Optional TensorFlow Lite model
labels.txt                      Model output labels
feedback_dataset/               Locally saved corrected examples
requirements.txt                Python dependencies
start_intellibin.ps1            PowerShell startup script
Waste_management - BackEnd Improved.ipynb
                                Model training and evaluation notebook
models/legacy_cnn/Waste_management - BackEnd.ipynb
                                Original CNN notebook retained for reference
```

## Troubleshooting

### Address already in use

Another copy of the application is already running. Open
<http://127.0.0.1:5000> or stop the existing terminal process with `Ctrl+C`.

### `python` is not recognized

Install 64-bit Python 3.11 and enable **Add Python to PATH** during
installation. Alternatively, replace `python` in the setup commands with
`py -3.11`.

### Model not found

Confirm these files are in the same folder as `app.py`:

```text
intellibin_final.keras
labels.txt
```

### First prediction is slow

The first prediction may take several seconds because TensorFlow initializes
the model. Later predictions should be faster.
