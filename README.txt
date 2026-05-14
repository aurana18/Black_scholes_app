HOW TO RUN THE BLACK-SCHOLES OPTION PRICING APPLICATION

===========================================================================

REQUIREMENTS:

- Python 3.8 or higher installed on your computer
- Internet connection (for first-time library installation)

===========================================================================

STEP 1: INSTALL PYTHON (if not already installed)

Download from: https://www.python.org/downloads/
Make sure to check "Add Python to PATH" during installation

To verify Python is installed, open a terminal and type:
python --version

===========================================================================

STEP 2: INSTALL REQUIRED LIBRARIES

Open a terminal (Command Prompt on Windows, Terminal on Mac/Linux)

Run the following command:

pip install streamlit numpy scipy matplotlib

If you get a permission error, try:
pip install --user streamlit numpy scipy matplotlib

Or on Mac/Linux:
pip3 install streamlit numpy scipy matplotlib

===========================================================================

STEP 3: RUN THE APPLICATION

Navigate to the folder containing black_scholes_app.py

For example:
cd C:\Users\YourName\Desktop\ProjectFolder

Then run:

streamlit run black_scholes_app.py

If that doesn't work, try:
python -m streamlit run black_scholes_app.py

===========================================================================

STEP 4: USE THE APPLICATION

The application will automatically open in your web browser at:
http://localhost:8501

If it doesn't open, manually type that address into your browser.

===========================================================================

HOW TO USE THE APP:

1. Adjust parameters using the sliders in the left sidebar:
   - Stock Price (S): 50 to 150
   - Strike Price (K): 50 to 150
   - Time to Maturity (T): 0.1 to 2.0 years
   - Risk-free Rate (r): 0% to 10%
   - Volatility (σ): 10% to 80%

2. Adjust numerical settings (optional):
   - Finite Difference: Time Steps (20 to 200)
   - Finite Difference: Price Steps (20 to 200)
   - Monte Carlo: Simulations (1,000 to 50,000)

3. Click the "Calculate All Methods" button

4. View results:
   - Option prices from all three methods
   - Error percentages
   - Computation times
   - Option Greeks (Delta, Gamma, Theta, Vega, Rho)

5. Explore the tabs:
   - "FDM Surface" - 3D visualisation of option value
   - "Monte Carlo Distribution" - histogram of simulated prices
   - "Price Profile" - option price vs stock price curve

===========================================================================

TROUBLESHOOTING:

Problem: "pip is not recognized"
Solution: Use python -m pip install streamlit numpy scipy matplotlib

Problem: "streamlit is not recognized"
Solution: Use python -m streamlit run black_scholes_app.py

Problem: Module not found error
Solution: Make sure all libraries are installed:
        pip install streamlit numpy scipy matplotlib

Problem: Port 8501 already in use
Solution: Run on a different port:
        streamlit run black_scholes_app.py --server.port 8502

===========================================================================

EXAMPLE TEST PARAMETERS:

For a standard at-the-money option, use:
- Stock Price (S): 100
- Strike Price (K): 100
- Time to Maturity (T): 1.0
- Risk-free Rate (r): 0.05
- Volatility (σ): 0.20

Expected results:
- Analytical price: ~$10.45
- Finite Difference: ~$10.61 (1.57% error with 50x50 grid)
- Monte Carlo: ~$10.45 (0.004% error with 10,000 simulations)

===========================================================================

SUPPORT:

For questions, contact: [Your email or leave blank]

===========================================================================