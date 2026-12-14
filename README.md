# MicPy — MicroscopyPython

**Python control software for a holographic light-sheet / line-confocal microscope with SLM-shaped beams.**

MicPy drives a complete optical setup from a single interactive Python shell: cameras, lasers, stages, galvo mirror, filter wheel and two spatial light modulators (SLMs). It generates holograms (Bessel, Gaussian, light-sheet beams) on the SLMs, synchronises everything through an NI-DAQ card, and records image stacks to disk.

![Python](https://img.shields.io/badge/python-2.7-blue)
![Platform](https://img.shields.io/badge/platform-Windows-lightgrey)
![GUI](https://img.shields.io/badge/GUI-wxPython%20%2B%20VTK-orange)

---

## Highlights

- **Hologram-based beam shaping:** Bessel, multi-Bessel, rectangular Bessel, Gaussian and Gaussian light-sheet beams, generated live on two SLMs (excitation + depletion / 2P beams side by side).
- **Several acquisition modes:** light-sheet mode, area mode, line-confocal live view, and custom (e.g. spiral) scans.
- **FLIR camera workflows:** averaged frame stacks, bead stacks, separate image files per frame, and HDF5 export.
- **Back-focal-plane (BFP) analysis:** ring-centre detection and I(k<sub>r</sub>) stacks.
- **Automatic beam alignment:** XZ / YZ tilt and centre correction through the SLM, plus ellipse-fit alignment.
- **Hardware-timed acquisition:** NI-DAQmx analog/digital output for galvo, laser modulation and camera triggering.
- **Interactive control:** wxPython control windows for every device, plus a live Python shell to script measurements.

## Supported hardware (LabB4 setup)

| Role | Device | Module |
|---|---|---|
| Fluorescence camera | Hamamatsu ORCA-Flash (DCAM API) | `Cameras/OrcaFlash.py` |
| Scatter / BFP camera | FLIR Grasshopper3 GS3-U3-23S6M-C (PySpin) | `Cameras/FLIR.py` |
| Sample stage | PI C-863 (GCS2 command set) | `Positioners.py` |
| Rotator | Faulhaber motion controller | `Positioners.py` |
| Galvo mirror | Analog positioner via NI-DAQ | `Positioners.py`, `NIDAQmx.py` |
| Lasers | Cobolt 06-MLD, KATANA (RS-232) | `Devices/LaserCobolt06MLD.py`, `Devices/LaserKATANA.py` |
| Filter wheel | TTI filter wheel (serial) | `Devices/FilterWheel.py` |
| SLMs | Hamamatsu X10468-04, Holoeye PLUTO | `Holograms.py`, `Controllers/HologramController.py` |

Device parameters (COM ports, DLL paths, calibrations) live in `MicroscopyPython/Settings.py`.

## Repository layout

```
trunk/
├── setupFiles/
│   └── setupLabB4Orca_FLIR_2P_Yatish_new.pyw   ← start the app here
├── MicroscopyPython/
│   ├── Microscopes/        # measurement logic (main: Lightsheet_single_Laser_sparse_flir_frames.py)
│   ├── Cameras/            # Orca Flash, FLIR
│   ├── Devices/            # lasers, filter wheel
│   ├── Positioners.py      # stages, rotator, galvo
│   ├── Holograms.py        # beam / hologram generation
│   ├── Controllers/        # SLM hologram controller
│   ├── HardwareManagers/   # camera managers, timed acquisition loops
│   ├── DataStructures/     # Wave, TIFF, HDF5 stacks and converters
│   ├── Displays/           # VTK, Direct2D, OpenGL, matplotlib displays
│   ├── wxGlade/, FormBuilder/  # GUI windows (sources: .wxg / .fbp)
│   ├── MicPyC/             # C extension for fast hologram calculation
│   ├── NIDAQmx.py          # NI-DAQmx wrapper
│   └── Settings.py         # hardware configuration
├── Theory/                 # physics, FFTW helpers, imaging simulation
└── External/               # third-party helpers (tifffile, ellipse fit, threads)
```

## Requirements

- **Windows** (the code uses `ctypes.windll` and Direct2D windows)
- **Python 2.7**. The original setup used Python(x,y) 2.7.2.3.
- Python packages: `numpy`, `scipy`, `matplotlib`, `wxPython`, `vtk`, `pyserial`, `tables` (PyTables), `PIL`
  - optional displays: `mayavi`, `chaco`
- Vendor SDKs / drivers:
  - Hamamatsu **DCAM-API** (`dcamapi.dll`)
  - FLIR **Spinnaker SDK** with **PySpin**
  - **NI-DAQmx** driver
  - PI, Cobolt, KATANA and SLM drivers as needed

## Getting started

1. Install Python 2.7, the packages above and the vendor drivers.
2. Add `trunk/` to your `PYTHONPATH` so that `MicroscopyPython`, `Theory` and `External` can be imported.
3. Check `MicroscopyPython/Settings.py` and update the COM ports, DLL paths and calibrations for your setup.
4. Start the application:

   ```bat
   python trunk\setupFiles\setupLabB4Orca_FLIR_2P_Yatish_new.pyw
   ```

   This opens the shell, the camera windows, the stage / rotator / galvo controls, connects the lasers and SLMs, and creates the microscope object `sm`.

5. Run measurements from the **control window** or straight from the shell, for example:

   ```python
   sm.startLightSheetMode()
   sm.startMeasurement()
   ```

> **Tip:** if a device is not connected, swap it for its dummy class (e.g. `CoboltRS232Dummy`, `Dummy_PI_C863_GCS2_Controller`, `DummyLaserScanner`). These are already listed as commented-out lines in the setup file.

## Data output

Each session automatically creates a dated working directory (set at the end of the setup file, currently `F://Yatish//MicPy_Data_Yatish//`). Measurements are saved there as TIFF / HDF5 stacks, along with XML/config files that record the measurement parameters.

## Notes

- The project was originally kept in SVN. This repository contains the cleaned-up code that is still used for the LabB4 setup.
- The GUI sources are `.wxg` (wxGlade) and `.fbp` (wxFormBuilder) files. The `_*.py` files are generated from them, so edit the source files rather than the generated code.
