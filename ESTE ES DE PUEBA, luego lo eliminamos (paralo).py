"""
================================================================================
FLIGHT DATA ANALYZER - Complete Tool for Aerodynamic Analysis
================================================================================
This script reads raw flight data (CSV/TXT with hex/decimal numbers),
applies your conversion formulas, calculates CL & CD, and provides
functions for data extraction and plotting.

Author: Flight Data Processing Tool
Date: 2026
================================================================================
"""

import pandas as pd
import numpy as np
import re
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
import seaborn as sns
from pathlib import Path

# Set plot style
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

# ====================================================================
# 1. CONFIGURATION - CHANGE THESE
# ====================================================================

INPUT_FILE = ""  #Our text file #ESTO PUEDE FALLAR
SEPARATOR = None  # None = auto-detect, or ',' , '\t' , ' '
WING_AREA_S = 16.165  # m^2
GRAVITY = 9.81  # m/s^2


# ====================================================================
# 2. NUMBER PARSER (Handles hex, decimal with dots, normal numbers)
# ====================================================================

def parse_number(value):
    """
    Convert ANY number format to float/int:
    - Hexadecimal: "023A" -> 570
    - Decimal with dots: "669.655.993.079.413" -> 669655993079413
    - Normal decimal: "1234" -> 1234
    - Empty/zero: 0
    """
    if pd.isna(value) or value == '' or value == '0':
        return 0.0

    value_str = str(value).strip()

    # Remove dots (thousand separators)
    if '.' in value_str and value_str.replace('.', '').replace('-', '').isdigit():
        value_str = value_str.replace('.', '')

    # Try as hexadecimal
    if re.match(r'^-?[0-9A-Fa-f]+$', value_str):
        try:
            if value_str.startswith('-'):
                return float(-int(value_str[1:], 16))
            return float(int(value_str, 16))
        except:
            pass

    # Try as decimal
    try:
        return float(value_str)
    except:
        print(f"⚠️ Warning: Could not convert '{value_str}'")
        return 0.0


# ====================================================================
# 3. FILE LOADER
# ====================================================================

def load_flight_data(filepath, separator=None):
    """
    Load flight data from CSV/TXT file with auto-detected separator.
    Returns raw DataFrame and detected separator.
    """
    print("\n" + "=" * 70)
    print("LOADING FLIGHT DATA")
    print("=" * 70)

    # Detect separator from first line
    if filepath is None or filepath == "":
        filepath = input("Enter file path: ").strip()
    with open(filepath, 'r', encoding='utf-8') as f:
        first_line = f.readline().strip()

    if separator is None:
        if '\t' in first_line:
            sep = '\t'
        elif ',' in first_line:
            sep = ','
        else:
            sep = ' '
    else:
        sep = separator

    print(f"📁 File: {filepath}")
    print(f"🔍 Detected separator: '{sep}'")

    # Load all data as strings to preserve hex values
    df_raw = pd.read_csv(filepath, sep=sep, dtype=str)

    print(f"📊 Shape: {df_raw.shape[0]} rows, {df_raw.shape[1]} columns")
    print(f"📋 Columns: {list(df_raw.columns)}")

    return df_raw, sep


# ====================================================================
# 4. TIME PROCESSING
# ====================================================================

def process_time(df_raw):
    """
    Create time column in seconds from Hour, Minute, Seconds columns if they exist.
    """
    df_time = pd.DataFrame()

    if 'Hour' in df_raw.columns and 'Minute' in df_raw.columns and 'Seconds' in df_raw.columns:
        df_time['Hour'] = df_raw['Hour'].apply(parse_number)
        df_time['Minute'] = df_raw['Minute'].apply(parse_number)
        df_time['Seconds'] = df_raw['Seconds'].apply(parse_number)
        df_time['Time_sec'] = df_time['Hour'] * 3600 + df_time['Minute'] * 60 + df_time['Seconds']
        print("✅ Time columns processed (Hour, Minute, Seconds)")
    else:
        df_time['Time_sec'] = range(len(df_raw))
        print("⚠️ No time columns found, using row index as time")

    return df_time


# ====================================================================
# 5. YOUR CONVERSION FUNCTIONS - EDIT THIS SECTION!
# ====================================================================

def apply_conversions(df_raw):
    """
    ★★★ EDIT THIS FUNCTION WITH YOUR EXACT CONVERSION FORMULAS ★★★

    Each conversion should follow this pattern:
        df_result['NEW_NAME'] = df_raw['ORIGINAL_COLUMN_NAME'].apply(parse_number) * FACTOR

    For two-column conversions (like N1%):
        raw_vals = df_raw['COL1'].apply(parse_number)
        scaler_vals = df_raw['COL2'].apply(parse_number)
        df_result['NEW_NAME'] = (raw_vals * 65536) / scaler_vals

    IMPORTANT: Use EXACT column names as they appear in your file!
    """

    df = pd.DataFrame()

    #Conversions part:
    # Example (DELETE THIS and put your actual conversions):
    df['Latitude_deg'] = df_raw['Latitude deg*10001750/90'].apply(lambda x: parse_number(x) * 90 / 10001750)
    df['Longitude_deg'] = df_raw['Longitude deg*65536*65536/360'].apply(lambda x: parse_number(x) * 360 / (65536**2))
    df['Altitude_m'] = df_raw['Altitude meters'].apply(parse_number)
    df['IAS_kts'] = df_raw['IAS kts*128'].apply(lambda x: parse_number(x) / 128)
    df['Alpha_rad'] = df_raw['Incidence Alpha rad'].apply(parse_number)
    df['Beta_rad'] = df_raw['Incidence Beta rad'].apply(parse_number)
    df['Thrust_lbf'] = df_raw['Prop1 thrust lbf'].apply(parse_number)
    df['q_lbf_sqft'] = df_raw['Dynamic pressure lbf_sqft'].apply(parse_number)
    df['Mass_slugs'] = df_raw['Current mass slugs'].apply(parse_number)
    df['Bank_deg'] = df_raw['Bank angle deg*65536*65536/360'].apply(lambda x: parse_number(x) * 360 / (65536**2))
    df['Pitch_deg'] = df_raw['Pitch deg*(-1)*65536*65536/360'].apply(lambda x: parse_number(x) * 360 / (-65536**2))
    df['Heading_deg'] = df_raw['Heading deg*65536*65536/360'].apply(lambda x: parse_number(x) * 360 / (65536**2))
    df['TAT_degC'] = df_raw['TAT degCelsius*256'].apply(lambda x: parse_number(x) / 256)
    df['Ambient_pressure_hPa'] = df_raw['Ambient pressure hPa'].apply(parse_number)
    df['Ambient_temp_degC'] = df_raw['Ambient temperature degCelsius'].apply(parse_number)
    df['Variometer_ft_s'] = df_raw['Variometer reading (TAS z body) ft_sec'].apply(parse_number)

    #Special case: Engine RPM (two columns)
    n1_raw = df_raw['Engine N1% *65536/N1scaler'].apply(parse_number)
    n1_scaler = df_raw['Engine N1scaler'].apply(parse_number)
    df['N1_percent'] = (n1_raw * 65536) / n1_scaler
    df['Engine_RPM'] = df['N1_percent'] * 27  # 100% N1 = 2700 RPM for Cessna 172

    # ========== END OF YOUR CONVERSIONS ==========

    # If no conversions were defined, copy all raw columns as numbers
    if len(df.columns) == 0:
        print("\n⚠️ No conversions defined! Copying raw columns as numbers...")
        for col in df_raw.columns:
            df[col] = df_raw[col].apply(parse_number)
        print("   Edit the 'apply_conversions()' function to add your formulas.")

    return df


# ====================================================================
# 6. AERODYNAMIC CALCULATIONS (CL, CD, etc.)
# ====================================================================

def calculate_aerodynamics(df, wing_area, g=GRAVITY):
    """
    Calculate CL (lift coefficient) and CD (drag coefficient) from flight data.
    Returns DataFrame with added aerodynamic parameters.
    """
    print("\n" + "=" * 70)
    print("AERODYNAMIC CALCULATIONS")
    print("=" * 70)

    df_aero = df.copy()

    # Required parameters check
    has_mass = 'Mass_slugs' in df_aero.columns or 'Current mass slugs' in df_aero.columns
    has_q = 'q_lbf_sqft' in df_aero.columns or 'Dynamic pressure lbf_sqft' in df_aero.columns
    has_thrust = 'Thrust_lbf' in df_aero.columns or 'Prop1 thrust lbf' in df_aero.columns

    # Convert to SI units
    if 'Mass_slugs' in df_aero.columns:
        df_aero['Mass_kg'] = df_aero['Mass_slugs'] * 14.5939
    elif 'Current mass slugs' in df_aero.columns:
        df_aero['Mass_kg'] = df_aero['Current mass slugs'] * 14.5939

    if 'Weight_N' not in df_aero.columns and 'Mass_kg' in df_aero.columns:
        df_aero['Weight_N'] = df_aero['Mass_kg'] * g

    if 'q_lbf_sqft' in df_aero.columns:
        df_aero['q_Pa'] = df_aero['q_lbf_sqft'] * 47.8803
    elif 'Dynamic pressure lbf_sqft' in df_aero.columns:
        df_aero['q_Pa'] = df_aero['Dynamic pressure lbf_sqft'] * 47.8803

    if 'Thrust_lbf' in df_aero.columns:
        df_aero['Thrust_N'] = df_aero['Thrust_lbf'] * 4.44822
    elif 'Prop1 thrust lbf' in df_aero.columns:
        df_aero['Thrust_N'] = df_aero['Prop1 thrust lbf'] * 4.44822

    # Calculate CL
    if all(col in df_aero.columns for col in ['Weight_N', 'q_Pa']):
        df_aero['CL'] = df_aero['Weight_N'] / (df_aero['q_Pa'] * wing_area)
        print("✅ CL calculated")
    else:
        print("⚠️ Cannot calculate CL: missing Weight_N or q_Pa")
        df_aero['CL'] = np.nan

    # Calculate flight path angle gamma if we have vertical speed
    if 'Variometer_ft_s' in df_aero.columns:
        df_aero['Vy_m_s'] = df_aero['Variometer_ft_s'] * 0.3048
    elif 'Variometer reading (TAS z body) ft_sec' in df_aero.columns:
        df_aero['Vy_m_s'] = df_aero['Variometer reading (TAS z body) ft_sec'] * 0.3048

    # Get airspeed
    if 'IAS_kts' in df_aero.columns:
        df_aero['V_ms'] = df_aero['IAS_kts'] * 0.514444
    elif 'IAS kts*128' in df_aero.columns:
        df_aero['V_ms'] = (df_aero['IAS kts*128'] / 128) * 0.514444

    # Calculate gamma and CD
    if all(col in df_aero.columns for col in ['Thrust_N', 'Weight_N', 'Vy_m_s', 'V_ms', 'q_Pa']):
        # Flight path angle (radians)
        df_aero['gamma_rad'] = np.arcsin(np.clip(
            df_aero['Vy_m_s'] / (df_aero['V_ms'] + 0.001), -1, 1))
        df_aero['gamma_deg'] = df_aero['gamma_rad'] * 180 / np.pi

        # Drag coefficient: CD = (Thrust - Weight*sin(gamma)) / (q * S)
        df_aero['CD'] = (df_aero['Thrust_N'] - df_aero['Weight_N'] * np.sin(df_aero['gamma_rad'])) / (
                    df_aero['q_Pa'] * wing_area)
        print("✅ CD calculated")
    else:
        print("⚠️ Cannot calculate CD: missing required parameters")
        df_aero['CD'] = np.nan

    # Lift-to-Drag ratio
    if 'CL' in df_aero.columns and 'CD' in df_aero.columns:
        df_aero['LD_ratio'] = df_aero['CL'] / df_aero['CD']
        print("✅ L/D ratio calculated")

    return df_aero


# ====================================================================
# 7. DATA EXTRACTION FUNCTIONS (What you asked for!)
# ====================================================================

def get_cell(df, row_index, column_name):
    """Get a single cell value by row index and column name"""
    return df.iloc[row_index][column_name]


def get_row(df, row_index):
    """Get entire row by index"""
    return df.iloc[row_index]


def get_column(df, column_name):
    """Get entire column as Series"""
    return df[column_name]


def get_rows_range(df, start_row, end_row):
    """Get range of rows [start_row:end_row]"""
    return df.iloc[start_row:end_row]


def get_by_time(df, t_start, t_end):
    """Get data within time window (if Time_sec column exists)"""
    if 'Time_sec' in df.columns:
        return df[(df['Time_sec'] >= t_start) & (df['Time_sec'] <= t_end)]
    else:
        print("⚠️ No 'Time_sec' column found")
        return df


def get_by_condition(df, condition):
    """Get data matching condition (e.g., df['RPM'] > 2000)"""
    return df[condition]


def get_stable_phases(df, rpm_column='Engine_RPM', rpm_target=None, tolerance=50, min_duration=10):
    """
    Detect stable flight phases based on constant RPM.
    Returns list of (start_idx, end_idx, avg_rpm) for each phase.
    """
    if rpm_column not in df.columns:
        print(f"⚠️ Column '{rpm_column}' not found")
        return []

    phases = []
    in_phase = False
    phase_start = 0

    for i in range(len(df)):
        rpm = df[rpm_column].iloc[i]

        if rpm_target is not None:
            is_stable = abs(rpm - rpm_target) <= tolerance
        else:
            # Auto-detect: RPM change less than tolerance over 5 seconds?
            is_stable = True  # Simplified

        if is_stable and not in_phase:
            in_phase = True
            phase_start = i
        elif not is_stable and in_phase:
            phase_duration = i - phase_start
            if phase_duration >= min_duration:
                avg_rpm = df[rpm_column].iloc[phase_start:i].mean()
                phases.append((phase_start, i, avg_rpm))
            in_phase = False

    # Check if last phase extends to end
    if in_phase:
        phase_duration = len(df) - phase_start
        if phase_duration >= min_duration:
            avg_rpm = df[rpm_column].iloc[phase_start:].mean()
            phases.append((phase_start, len(df), avg_rpm))

    print(f"✅ Found {len(phases)} stable phases")
    return phases


# ====================================================================
# 8. PLOTTING FUNCTIONS
# ====================================================================

def plot_time_series(df, variables, time_col='Time_sec', figsize=(14, 8)):
    """Plot multiple variables vs time"""
    if time_col not in df.columns:
        print(f"⚠️ Column '{time_col}' not found")
        return

    n_vars = len(variables)
    fig, axes = plt.subplots(n_vars, 1, figsize=figsize, sharex=True)
    if n_vars == 1:
        axes = [axes]

    for ax, var in zip(axes, variables):
        if var in df.columns:
            ax.plot(df[time_col], df[var], linewidth=1)
            ax.set_ylabel(var)
            ax.grid(True, alpha=0.3)
        else:
            ax.text(0.5, 0.5, f"Missing: {var}", ha='center', transform=ax.transAxes)
            ax.set_ylabel(var)

    axes[-1].set_xlabel('Time (seconds)')
    plt.suptitle('Flight Data Time Series', fontsize=14, fontweight='bold')
    plt.tight_layout()
    return fig


def plot_polar(df, cl_col='CL', cd_col='CD', figsize=(10, 8)):
    """Plot CL vs CD (drag polar)"""
    if cl_col not in df.columns or cd_col not in df.columns:
        print(f"⚠️ Cannot plot polar: missing {cl_col} or {cd_col}")
        return

    # Filter valid data
    valid = df[(df[cl_col].notna()) & (df[cd_col].notna()) & (df[cd_col] > 0)]

    fig, ax = plt.subplots(figsize=figsize)
    scatter = ax.scatter(valid[cd_col], valid[cl_col], c=valid['Time_sec'] if 'Time_sec' in valid.columns else 'blue',
                         cmap='viridis', s=10, alpha=0.7)
    ax.set_xlabel('Drag Coefficient (CD)', fontsize=12)
    ax.set_ylabel('Lift Coefficient (CL)', fontsize=12)
    ax.set_title('Aerodynamic Drag Polar', fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3)

    if 'Time_sec' in valid.columns:
        cbar = plt.colorbar(scatter)
        cbar.set_label('Time (s)')

    # Add best L/D point if possible
    if 'LD_ratio' in valid.columns:
        best_idx = valid['LD_ratio'].idxmax()
        best_cd = valid.loc[best_idx, cd_col]
        best_cl = valid.loc[best_idx, cl_col]
        ax.plot(best_cd, best_cl, 'r*', markersize=15, label=f'Best L/D = {valid["LD_ratio"].max():.1f}')
        ax.legend()

    plt.tight_layout()
    return fig


def plot_cl_vs_alpha(df, cl_col='CL', alpha_col='Alpha_deg', figsize=(10, 8)):
    """Plot CL vs Angle of Attack"""
    if cl_col not in df.columns or alpha_col not in df.columns:
        print(f"⚠️ Cannot plot CL vs Alpha: missing {cl_col} or {alpha_col}")
        return

    valid = df[(df[cl_col].notna()) & (df[alpha_col].notna())]

    fig, ax = plt.subplots(figsize=figsize)
    ax.scatter(valid[alpha_col], valid[cl_col], c=valid['Time_sec'] if 'Time_sec' in valid.columns else 'blue',
               cmap='plasma', s=10, alpha=0.7)
    ax.set_xlabel('Angle of Attack (degrees)', fontsize=12)
    ax.set_ylabel('Lift Coefficient (CL)', fontsize=12)
    ax.set_title('Lift Coefficient vs Angle of Attack', fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3)
    ax.axhline(y=0, color='k', linestyle='-', alpha=0.3)
    ax.axvline(x=0, color='k', linestyle='-', alpha=0.3)

    plt.tight_layout()
    return fig


def plot_ld_ratio(df, x_col='Time_sec', ld_col='LD_ratio', figsize=(12, 6)):
    """Plot L/D ratio over time"""
    if ld_col not in df.columns:
        print(f"⚠️ Column '{ld_col}' not found")
        return

    fig, ax = plt.subplots(figsize=figsize)
    ax.plot(df[x_col], df[ld_col], linewidth=1.5)
    ax.set_xlabel('Time (seconds)', fontsize=12)
    ax.set_ylabel('Lift-to-Drag Ratio (L/D)', fontsize=12)
    ax.set_title('Aerodynamic Efficiency Over Time', fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3)
    ax.axhline(y=df[ld_col].max(), color='r', linestyle='--', alpha=0.5, label=f'Max L/D = {df[ld_col].max():.1f}')
    ax.legend()

    plt.tight_layout()
    return fig


def plot_all(df):
    """Generate all standard plots"""
    print("\n" + "=" * 70)
    print("GENERATING PLOTS")
    print("=" * 70)

    # Time series of key parameters
    key_vars = []
    for var in ['Altitude_m', 'IAS_kts', 'Engine_RPM', 'Alpha_deg', 'CL', 'CD', 'LD_ratio']:
        if var in df.columns:
            key_vars.append(var)

    if key_vars:
        plot_time_series(df, key_vars)
        plt.savefig('time_series.png', dpi=150)
        print("✅ Saved: time_series.png")

    # Drag polar
    if 'CL' in df.columns and 'CD' in df.columns:
        plot_polar(df)
        plt.savefig('drag_polar.png', dpi=150)
        print("✅ Saved: drag_polar.png")

    # CL vs Alpha
    if 'CL' in df.columns and 'Alpha_deg' in df.columns:
        plot_cl_vs_alpha(df)
        plt.savefig('cl_vs_alpha.png', dpi=150)
        print("✅ Saved: cl_vs_alpha.png")

    # L/D ratio
    if 'LD_ratio' in df.columns:
        plot_ld_ratio(df)
        plt.savefig('ld_ratio.png', dpi=150)
        print("✅ Saved: ld_ratio.png")

    plt.show()


# ====================================================================
# 9. MAIN PIPELINE
# ====================================================================

def main():
    """Main execution pipeline"""
    print("\n" + "=" * 70)
    print("FLIGHT DATA ANALYZER v2.0")
    print("Aerodynamic Analysis Tool")
    print("=" * 70)

    # Load data
    df_raw, sep = load_flight_data(INPUT_FILE, SEPARATOR)

    # Show raw data preview
    print("\n📄 RAW DATA PREVIEW (first 3 rows):")
    print(df_raw.head(3))

    # Show column information
    print("\n📋 COLUMN INFORMATION:")
    for i, col in enumerate(df_raw.columns):
        sample = df_raw[col].iloc[0] if len(df_raw) > 0 else "N/A"
        print(f"  [{i}] {col[:50]}... -> sample: {sample}")

    # Process time
    df_time = process_time(df_raw)

    # Apply your conversions
    df_converted = apply_conversions(df_raw)

    # Combine everything
    df_all = pd.concat([df_time, df_converted], axis=1)

    # Calculate aerodynamics
    df_final = calculate_aerodynamics(df_all, wing_area=WING_AREA_S, g=GRAVITY)

    # Filter out invalid data (altitude > 0, speed > 10 knots)
    if 'Altitude_m' in df_final.columns:
        df_final = df_final[df_final['Altitude_m'] > 0]
    if 'IAS_kts' in df_final.columns:
        df_final = df_final[df_final['IAS_kts'] > 10]

    # Save results
    output_file = 'flight_data_processed.csv'
    df_final.to_csv(output_file, index=False)
    print(f"\n💾 Processed data saved to: {output_file}")

    # Summary statistics
    print("\n" + "=" * 70)
    print("DATA SUMMARY STATISTICS")
    print("=" * 70)
    numeric_cols = df_final.select_dtypes(include=[np.number]).columns
    print(df_final[numeric_cols].describe())

    # Generate plots
    plot_all(df_final)

    return df_final


# ====================================================================
# 10. QUICK ACCESS FUNCTIONS FOR INTERACTIVE USE
# ====================================================================

# Global variable to store processed data (after running main)
processed_data = None


def quick_extract():
    """Interactive data extraction after running main()"""
    global processed_data
    if processed_data is None:
        print("⚠️ Run main() first to load and process data")
        return

    print("\n" + "=" * 70)
    print("QUICK EXTRACTION TOOLS")
    print("=" * 70)
    print("""
    Available functions on 'processed_data' DataFrame:

    # Get specific cell
    processed_data.iloc[row, col]
    processed_data.loc[row_index, 'ColumnName']

    # Get rows/columns
    processed_data.iloc[100:200]           # rows 100-200
    processed_data['ColumnName']           # entire column
    processed_data[['CL', 'CD']]           # multiple columns

    # Filtering
    processed_data[processed_data['Engine_RPM'] > 2000]
    processed_data[(processed_data['Time_sec'] >= 100) & (processed_data['Time_sec'] <= 200)]

    # Quick stats
    processed_data['CL'].mean()
    processed_data['CL'].max()
    processed_data.describe()
    """)

    return processed_data


# ====================================================================
# 11. RUN THE ANALYSIS
# ====================================================================

if __name__ == "__main__":
    processed_data = main()

    print("\n" + "=" * 70)
    print("✅ ANALYSIS COMPLETE!")
    print("=" * 70)
    print("""
    OUTPUT FILES:
      - flight_data_processed.csv : All converted data
      - time_series.png           : Time series plots
      - drag_polar.png            : CL vs CD polar
      - cl_vs_alpha.png           : CL vs Angle of Attack
      - ld_ratio.png              : L/D ratio over time

    TO ACCESS DATA INTERACTIVELY:
      processed_data['ColumnName']           # Get column
      processed_data.iloc[100]               # Get row 100
      processed_data[processed_data['CL'] > 1]  # Filter
    """)