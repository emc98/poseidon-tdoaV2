POSEIDON TDOA – Senior Design Project
=====================================

MATLAB project for Time Difference of Arrival (TDOA) localization of
underwater sound sources. Includes a radar-style GUI that updates every
0.5 seconds.

----------------------------------------------------------------------
FEATURES
----------------------------------------------------------------------
- Real-time GUI with hydrophones + estimated source position
- Simulation mode: generates fake hydrophone signals
- File mode: reads .bin or .csv from TI HSDC Pro
  (ADS5294EVM + TSW1400EVM boards)
- Currently set up for 2D (square hydrophone array)

----------------------------------------------------------------------
HOW TO RUN
----------------------------------------------------------------------
1. Clone this repo: git clone https://github.com/team9senior/senior_design.git

2. Open MATLAB and set this folder as the current directory.

3. Run:
   POSEIDON_TDOA_App

----------------------------------------------------------------------
MODES
----------------------------------------------------------------------
Simulation (default):
- Shows a moving red target in the GUI.
- Controlled by this line in POSEIDON_TDOA_App.m:
  dataMode = "simulate";

File mode (real data from TI boards):
- Switch to:
  dataMode = "files";
  watchDir = "C:\HSDC\captures";   % folder where HSDC Pro saves files
  fileGlob = "*.bin";              % or "*.csv"
  nch      = 4;                    % number of channels
  adcDtype = "int16";              % ADC word size

----------------------------------------------------------------------
2D HYDROPHONE LAYOUT (square, side = 0.3 m)
----------------------------------------------------------------------
hpos = [0.00  0.00  0.00;
        0.30  0.00  0.00;
        0.30  0.30  0.00;
        0.00  0.30  0.00];

----------------------------------------------------------------------
NOTES
----------------------------------------------------------------------
- If you see "Matrix is singular" warnings, increase damping (lambda)
  in multilaterationGN.m.
- .bin files are raw interleaved int16 data.
  If your ADC configuration changes, edit readBinInterleaved.m.
