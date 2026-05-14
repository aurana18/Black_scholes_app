import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import norm
import time

# Set page config
st.set_page_config(page_title="Black-Scholes Numerical Methods", layout="wide")

# Title
st.title("Black-Scholes Option Pricing: Numerical Methods Comparison")
st.markdown(
    """
This app calculates European call option prices using:
1. **Analytical Black-Scholes formula** (exact solution)
2. **Explicit Finite Difference Method** (numerical PDE solution)
3. **Monte Carlo Simulation** (stochastic simulation)
"""
)

# Sidebar for inputs
with st.sidebar:
    st.header("Parameters")

    S = st.slider("Stock Price (S)", 50.0, 150.0, 100.0, 1.0)
    K = st.slider("Strike Price (K)", 50.0, 150.0, 100.0, 1.0)
    T = st.slider("Time to Maturity (T in years)", 0.1, 2.0, 1.0, 0.1)
    r = st.slider("Risk-free Rate (r)", 0.0, 0.1, 0.05, 0.01)
    sigma = st.slider("Volatility (σ)", 0.1, 0.8, 0.2, 0.05)

    st.header("Numerical Settings")
    N = st.slider("Finite Difference: Time Steps", 20, 100, 50)
    M = st.slider("Finite Difference: Price Steps", 20, 100, 50)
    mc_simulations = st.slider("Monte Carlo: Simulations", 1000, 50000, 10000)

    calculate = st.button("Calculate All Methods", type="primary")


def black_scholes_analytical(S, K, T, r, sigma, option_type="call"):
    d1 = (np.log(S / K) + (r + 0.5 * sigma**2) * T) / (sigma * np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)
    if option_type == "call":
        price = S * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)
    else:
        price = K * np.exp(-r * T) * norm.cdf(-d2) - S * norm.cdf(-d1)
    return price, d1, d2


def finite_difference_explicit(S, K, T, r, sigma, N=50, M=50, option_type="call"):
    """
    Explicit finite difference scheme for Black-Scholes PDE.
    This is a simplified, stable implementation.
    """

    # Grid parameters
    Smax = 4 * K  # Large enough upper bound
    S_min = 0

    dS = (Smax - S_min) / M  # Price step
    dt = T / N  # Time step

    # Create grid
    S_values = np.linspace(S_min, Smax, M + 1)
    V = np.zeros((M + 1, N + 1))

    # Terminal condition: payoff at expiry (time T)
    if option_type == "call":
        V[:, N] = np.maximum(S_values - K, 0)
    else:
        V[:, N] = np.maximum(K - S_values, 0)

    # Boundary conditions
    V[0, :] = 0  # S = 0: option worth 0

    if option_type == "call":
        # For large S, option price ≈ S - K*e^(-r(T-t))
        for j in range(N, -1, -1):
            tau = T - j * dt
            V[M, j] = Smax - K * np.exp(-r * tau)
    else:
        V[M, :] = 0  # Put option worth 0 at large S

    # Coefficients for explicit scheme
    # Using the transformation x = ln(S) for better stability

    # Loop backwards in time
    for j in range(N - 1, -1, -1):
        for i in range(1, M):
            # Use natural grid (not log)
            Si = S_values[i]

            # Finite difference coefficients
            a = 0.5 * dt * (sigma**2 * Si**2 / dS**2 - r * Si / dS)
            b = 1 - dt * (sigma**2 * Si**2 / dS**2 + r)
            c = 0.5 * dt * (sigma**2 * Si**2 / dS**2 + r * Si / dS)

            # Calculate new value
            val = a * V[i - 1, j + 1] + b * V[i, j + 1] + c * V[i + 1, j + 1]

            # Ensure no arbitrage (option value >= intrinsic value)
            intrinsic = max(Si - K, 0) if option_type == "call" else max(K - Si, 0)
            V[i, j] = max(val, intrinsic)

            # Also ensure no negative values
            if V[i, j] < 0:
                V[i, j] = 0

    # Interpolate to get price at current S
    price = np.interp(S, S_values, V[:, 0])

    # Final sanity check
    intrinsic = max(S - K, 0) if option_type == "call" else max(K - S, 0)
    price = max(price, intrinsic)

    return price, V, S_values


def monte_carlo_price(S, K, T, r, sigma, n_simulations=10000, option_type="call"):
    np.random.seed(42)
    Z = np.random.normal(0, 1, n_simulations)
    ST = S * np.exp((r - 0.5 * sigma**2) * T + sigma * np.sqrt(T) * Z)
    if option_type == "call":
        payoffs = np.maximum(ST - K, 0)
    else:
        payoffs = np.maximum(K - ST, 0)
    price = np.exp(-r * T) * np.mean(payoffs)
    std_error = np.exp(-r * T) * np.std(payoffs) / np.sqrt(n_simulations)
    return price, std_error, ST


if calculate:
    st.header("Results")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.subheader("1. Analytical Solution")
        start_time = time.time()
        analytical_price, d1, d2 = black_scholes_analytical(S, K, T, r, sigma, "call")
        analytical_time = time.time() - start_time
        st.metric("Call Option Price", f"${analytical_price:.4f}")
        st.metric("d1", f"{d1:.4f}")
        st.metric("d2", f"{d2:.4f}")
        st.caption(f"Time: {analytical_time*1000:.2f} ms")

    with col2:
        st.subheader("2. Finite Difference Method")
        start_time = time.time()
        fd_price, V_grid, S_grid = finite_difference_explicit(
            S, K, T, r, sigma, N, M, "call"
        )
        fd_time = time.time() - start_time
        st.metric("Call Option Price", f"${fd_price:.4f}")
        error_pct = abs(fd_price - analytical_price) / analytical_price * 100
        st.metric("Error vs Analytical", f"{error_pct:.4f}%")
        st.caption(f"Time: {fd_time*1000:.2f} ms | Grid: {N}×{M}")

    with col3:
        st.subheader("3. Monte Carlo Simulation")
        start_time = time.time()
        mc_price, mc_error, ST_paths = monte_carlo_price(
            S, K, T, r, sigma, mc_simulations, "call"
        )
        mc_time = time.time() - start_time
        st.metric("Call Option Price", f"${mc_price:.4f}")
        st.metric("Standard Error", f"${mc_error:.4f}")
        mc_error_pct = abs(mc_price - analytical_price) / analytical_price * 100
        st.metric("Error vs Analytical", f"{mc_error_pct:.4f}%")
        st.caption(f"Time: {mc_time*1000:.2f} ms | Simulations: {mc_simulations:,}")

    st.divider()
    st.subheader("Summary Table")
    summary_data = {
        "Method": ["Analytical", "Finite Difference", "Monte Carlo"],
        "Price ($)": [f"{analytical_price:.4f}", f"{fd_price:.4f}", f"{mc_price:.4f}"],
        "Error (%)": ["—", f"{error_pct:.4f}", f"{mc_error_pct:.4f}"],
        "Time (ms)": [
            f"{analytical_time*1000:.1f}",
            f"{fd_time*1000:.1f}",
            f"{mc_time*1000:.1f}",
        ],
    }
    st.table(summary_data)

    st.subheader("Visualizations")

    tab1, tab2, tab3 = st.tabs(
        ["FDM Surface", "Monte Carlo Distribution", "Price Profile"]
    )

    with tab1:
        fig, ax = plt.subplots(figsize=(10, 8))

        price_grid = S_grid
        time_grid = np.linspace(0, T, N + 1)
        price_mesh, time_mesh = np.meshgrid(price_grid, time_grid)

        V_grid_corrected = V_grid.T

        # Use bounds to prevent extreme values
        v_min = max(-100, np.min(V_grid_corrected))
        v_max = min(1000, np.max(V_grid_corrected))
        v_levels = np.linspace(v_min, v_max, 30)

        surf = ax.contourf(
            price_mesh,
            time_mesh,
            V_grid_corrected,
            levels=v_levels,
            cmap="plasma",
            extend="both",
        )

        ax.set_xlabel("Stock Price ($)", fontsize=12)
        ax.set_ylabel("Time to Maturity (years)", fontsize=12)
        ax.set_title(
            f"Explicit FDM: Call Option Value Surface (Grid: {N}×{M})", fontsize=14
        )
        ax.axvline(x=S, color="cyan", linestyle="--", linewidth=2, label=f"S = {S}")
        ax.axvline(x=K, color="white", linestyle="--", linewidth=2, label=f"K = {K}")
        ax.legend()

        cbar = plt.colorbar(surf, ax=ax, label="Option Value ($)")
        cbar.ax.tick_params(labelsize=10)

        st.pyplot(fig)

    with tab2:
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.hist(ST_paths, bins=50, alpha=0.7, color="steelblue", edgecolor="black")
        ax.axvline(
            x=K, color="red", linestyle="--", linewidth=2, label=f"Strike (K={K})"
        )
        ax.axvline(
            x=S, color="green", linestyle="--", linewidth=2, label=f"Current (S={S})"
        )
        ax.set_xlabel("Stock Price at Maturity ($)", fontsize=12)
        ax.set_ylabel("Frequency", fontsize=12)
        ax.set_title(
            f"Monte Carlo: Terminal Price Distribution ({mc_simulations:,} simulations)",
            fontsize=14,
        )
        ax.legend()
        st.pyplot(fig)

    with tab3:
        S_range = np.linspace(max(10, K * 0.3), K * 1.7, 100)
        prices_analytical = []
        for s in S_range:
            p, _, _ = black_scholes_analytical(s, K, T, r, sigma, "call")
            prices_analytical.append(p)
        prices_analytical = np.array(prices_analytical)

        fig, ax = plt.subplots(figsize=(10, 6))
        ax.plot(S_range, prices_analytical, "b-", linewidth=2, label="Analytical")
        ax.axvline(
            x=S, color="green", linestyle="--", alpha=0.5, label=f"Current S={S}"
        )
        ax.axvline(x=K, color="red", linestyle="--", alpha=0.5, label=f"Strike K={K}")
        ax.fill_between(
            S_range[S_range >= K],
            prices_analytical[S_range >= K],
            alpha=0.3,
            color="green",
            label="In-the-money",
        )
        ax.set_xlabel("Stock Price ($)", fontsize=12)
        ax.set_ylabel("Option Price ($)", fontsize=12)
        ax.set_title("European Call Option Price Profile", fontsize=14)
        ax.grid(True, alpha=0.3)
        ax.legend()
        st.pyplot(fig)

    st.subheader("Option Greeks (Analytical)")
    delta = norm.cdf(d1)
    gamma = norm.pdf(d1) / (S * sigma * np.sqrt(T))
    theta = -(S * norm.pdf(d1) * sigma) / (2 * np.sqrt(T)) - r * K * np.exp(
        -r * T
    ) * norm.cdf(d2)
    vega = S * norm.pdf(d1) * np.sqrt(T)
    rho = K * T * np.exp(-r * T) * norm.cdf(d2)

    greek_cols = st.columns(5)
    greeks = [
        ("Δ Delta", delta, "Price change per $1 change in S"),
        ("Γ Gamma", gamma, "Delta change per $1 change in S"),
        ("Θ Theta", theta, "Time decay (per year)"),
        ("ν Vega", vega, "Price change per 1% change in σ"),
        ("ρ Rho", rho, "Price change per 1% change in r"),
    ]
    for col, (name, value, desc) in zip(greek_cols, greeks):
        with col:
            st.metric(name, f"{value:.4f}")
            st.caption(desc)

else:
    st.info(
        "Adjust parameters in the sidebar and click 'Calculate All Methods' to see results!"
    )
    st.subheader("Example Calculation (At-The-Money Call)")
    example_params = {
        "Stock Price (S)": 100,
        "Strike Price (K)": 100,
        "Time to Maturity (T)": 1.0,
        "Risk-free Rate (r)": 0.05,
        "Volatility (σ)": 0.2,
    }
    for param, value in example_params.items():
        st.write(f"**{param}:** {value}")

st.divider()
st.caption("Black-Scholes Numerical Methods Project | University of Bradford")
