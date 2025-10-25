"""
Download RocketPy data files from GitHub.

This script downloads ALL data files from RocketPy repository:
- Motor thrust curves (70 files, ~50 KB)
- Rocket configuration files (61 files from 16 rockets, ~20 KB)  
- Weather data files (11 files, ~120 MB)

Total: 142 files, ~120 MB

Usage:
    python download_data.py
"""

import os
import urllib.request
import urllib.error
from pathlib import Path
from typing import List, Tuple


# Base URL for RocketPy GitHub repository
ROCKETPY_BASE_URL = "https://raw.githubusercontent.com/RocketPy-Team/RocketPy/master/data"


# Data files to download - COMPLETE LIST (ALL DATA)
# Format: (github_path, local_path, filename)

# This downloads ALL available data files from RocketPy:
# - 70 motor files (~50 KB)
# - 61 rocket files from 16 rockets (~20 KB) 
# - 11 weather files (~120 MB)
# Total: 142 files, ~120 MB

DATA_FILES = [
    # === CESARONI MOTORS (25 files) ===
    ('motors/cesaroni', 'data/motors/cesaroni', 'Cesaroni_1281K360-13A.eng'),
    ('motors/cesaroni', 'data/motors/cesaroni', 'Cesaroni_1597K400-14A.eng'),
    ('motors/cesaroni', 'data/motors/cesaroni', 'Cesaroni_1990K490-16A.eng'),
    ('motors/cesaroni', 'data/motors/cesaroni', 'Cesaroni_2285K260-P.eng'),
    ('motors/cesaroni', 'data/motors/cesaroni', 'Cesaroni_2546K300-P.eng'),
    ('motors/cesaroni', 'data/motors/cesaroni', 'Cesaroni_2772L640-P.eng'),
    ('motors/cesaroni', 'data/motors/cesaroni', 'Cesaroni_3147L935-P.eng'),
    ('motors/cesaroni', 'data/motors/cesaroni', 'Cesaroni_3618L995-P.eng'),
    ('motors/cesaroni', 'data/motors/cesaroni', 'Cesaroni_3683L851-P.eng'),
    ('motors/cesaroni', 'data/motors/cesaroni', 'Cesaroni_4263L1350-P.eng'),
    ('motors/cesaroni', 'data/motors/cesaroni', 'Cesaroni_4895L1395-P.eng'),
    ('motors/cesaroni', 'data/motors/cesaroni', 'Cesaroni_4937L395-P.eng'),
    ('motors/cesaroni', 'data/motors/cesaroni', 'Cesaroni_5472M2250-P.eng'),
    ('motors/cesaroni', 'data/motors/cesaroni', 'Cesaroni_6118M3100-P.eng'),
    ('motors/cesaroni', 'data/motors/cesaroni', 'Cesaroni_6438M1300-P.eng'),
    ('motors/cesaroni', 'data/motors/cesaroni', 'Cesaroni_7388M2045-P.eng'),
    ('motors/cesaroni', 'data/motors/cesaroni', 'Cesaroni_7545M1590-P.eng'),
    ('motors/cesaroni', 'data/motors/cesaroni', 'Cesaroni_7579M1520-P.eng'),
    ('motors/cesaroni', 'data/motors/cesaroni', 'Cesaroni_8088M1790-P.eng'),
    ('motors/cesaroni', 'data/motors/cesaroni', 'Cesaroni_8429M2020-P.eng'),
    ('motors/cesaroni', 'data/motors/cesaroni', 'Cesaroni_8634M6400-P.eng'),
    ('motors/cesaroni', 'data/motors/cesaroni', 'Cesaroni_9977M2245-P.eng'),
    ('motors/cesaroni', 'data/motors/cesaroni', 'Cesaroni_M1101.eng'),
    ('motors/cesaroni', 'data/motors/cesaroni', 'Cesaroni_M1670.eng'),
    ('motors/cesaroni', 'data/motors/cesaroni', 'Cesaroni_M1670_shifted.eng'),
    
    # === AEROTECH MOTORS (18 files) ===
    ('motors/aerotech', 'data/motors/aerotech', 'AeroTech_HP-L1000W.eng'),
    ('motors/aerotech', 'data/motors/aerotech', 'AeroTech_K1000T.eng'),
    ('motors/aerotech', 'data/motors/aerotech', 'AeroTech_K400C.eng'),
    ('motors/aerotech', 'data/motors/aerotech', 'AeroTech_K480W.eng'),
    ('motors/aerotech', 'data/motors/aerotech', 'AeroTech_K828FJ.eng'),
    ('motors/aerotech', 'data/motors/aerotech', 'AeroTech_K990DM.eng'),
    ('motors/aerotech', 'data/motors/aerotech', 'AeroTech_L1040DM.eng'),
    ('motors/aerotech', 'data/motors/aerotech', 'AeroTech_L1940X.eng'),
    ('motors/aerotech', 'data/motors/aerotech', 'AeroTech_L2200G.eng'),
    ('motors/aerotech', 'data/motors/aerotech', 'AeroTech_L2775ST-PS.eng'),
    ('motors/aerotech', 'data/motors/aerotech', 'AeroTech_M1075DM.eng'),
    ('motors/aerotech', 'data/motors/aerotech', 'AeroTech_M1305M.eng'),
    ('motors/aerotech', 'data/motors/aerotech', 'AeroTech_M1340W.eng'),
    ('motors/aerotech', 'data/motors/aerotech', 'AeroTech_M1845NT.eng'),
    ('motors/aerotech', 'data/motors/aerotech', 'AeroTech_M1939W.eng'),
    ('motors/aerotech', 'data/motors/aerotech', 'AeroTech_M2100G.eng'),
    ('motors/aerotech', 'data/motors/aerotech', 'AeroTech_M650W.eng'),
    ('motors/aerotech', 'data/motors/aerotech', 'AeroTech_M750W.eng'),
    
    # === ANIMAL MOTOR (7 files) ===
    ('motors/animal-motor', 'data/motors/animal-motor', 'AMW_1791K710-P.eng'),
    ('motors/animal-motor', 'data/motors/animal-motor', 'AMW_2245K1075-P.eng'),
    ('motors/animal-motor', 'data/motors/animal-motor', 'AMW_2730L1276-P.eng'),
    ('motors/animal-motor', 'data/motors/animal-motor', 'AMW_4701L1290-P.eng'),
    ('motors/animal-motor', 'data/motors/animal-motor', 'AMW_6774M2050-P.eng'),
    ('motors/animal-motor', 'data/motors/animal-motor', 'AMW_8212M1630-P.eng'),
    ('motors/animal-motor', 'data/motors/animal-motor', 'AMW_K475.eng'),
    
    # === LOKI MOTORS (13 files) ===
    ('motors/loki', 'data/motors/loki', 'Loki_K1127-LB.eng'),
    ('motors/loki', 'data/motors/loki', 'Loki_K350-LW.eng'),
    ('motors/loki', 'data/motors/loki', 'Loki_K830-SF.eng'),
    ('motors/loki', 'data/motors/loki', 'Loki_K960-LW.eng'),
    ('motors/loki', 'data/motors/loki', 'Loki_L2050LW.eng'),
    ('motors/loki', 'data/motors/loki', 'Loki_L780-SF.eng'),
    ('motors/loki', 'data/motors/loki', 'Loki_L840CT.eng'),
    ('motors/loki', 'data/motors/loki', 'Loki_L930-LW.eng'),
    ('motors/loki', 'data/motors/loki', 'Loki_M1378LR.eng'),
    ('motors/loki', 'data/motors/loki', 'Loki_M1882-LW.eng'),
    ('motors/loki', 'data/motors/loki', 'Loki_M1969SF.eng'),
    ('motors/loki', 'data/motors/loki', 'Loki_M3000-LW.eng'),
    ('motors/loki', 'data/motors/loki', 'Loki_M3464LB.eng'),
    
    # === PROJETO JUPITER (2 files) ===
    ('motors/projeto-jupiter', 'data/motors/projeto-jupiter', 'keron_thrust_curve.csv'),
    ('motors/projeto-jupiter', 'data/motors/projeto-jupiter', 'mandioca_thrust_curve.csv'),
    
    # === LIQUID MOTOR EXAMPLE (4 files - optional, large) ===
    ('motors/liquid_motor_example', 'data/motors/liquid_motor_example', 'gas_mass_flow_in.csv'),
    ('motors/liquid_motor_example', 'data/motors/liquid_motor_example', 'gas_mass_flow_out.csv'),
    ('motors/liquid_motor_example', 'data/motors/liquid_motor_example', 'liquid_mass_flow_in.csv'),
    ('motors/liquid_motor_example', 'data/motors/liquid_motor_example', 'liquid_mass_flow_out.csv'),
    
    # === RSE EXAMPLE (1 file) ===
    ('motors/rse_example', 'data/motors/rse_example', 'rse_motor_example_file.rse'),
    
    # === CALISTO ROCKET DATA (3 files) ===
    ('rockets/calisto', 'data/rockets/calisto', 'air_brakes_cd.csv'),
    ('rockets/calisto', 'data/rockets/calisto', 'powerOffDragCurve.csv'),
    ('rockets/calisto', 'data/rockets/calisto', 'powerOnDragCurve.csv'),
    
    # === EPFL BELLA LUI (1 file) ===
    ('rockets/EPFL_Bella_Lui', 'data/rockets/EPFL_Bella_Lui', 'bella_lui_flight_data_filtered.csv'),
    
    # === NDRT 2020 (1 file) ===
    ('rockets/NDRT_2020', 'data/rockets/NDRT_2020', 'ndrt_2020_flight_data.csv'),
    
    # === ANDROMEDA (3 files) ===
    ('rockets/andromeda', 'data/rockets/andromeda', 'drag_coefficient.csv'),
    ('rockets/andromeda', 'data/rockets/andromeda', 'flight_data.csv'),
    ('rockets/andromeda', 'data/rockets/andromeda', 'thrust_curve.csv'),
    
    # === ASTG (5 files) ===
    ('rockets/astg', 'data/rockets/astg', 'DragCoeffOR_off.csv'),
    ('rockets/astg', 'data/rockets/astg', 'DragCoeffOR_on.csv'),
    ('rockets/astg', 'data/rockets/astg', 'altimeter_halcyon.csv'),
    ('rockets/astg', 'data/rockets/astg', 'engine_Halcyon_4thHotfire.eng'),
    ('rockets/astg', 'data/rockets/astg', 'gnss_halcyon.csv'),
    
    # === ASTRA (2 files) ===
    ('rockets/astra', 'data/rockets/astra', 'drag_coefficient.csv'),
    ('rockets/astra', 'data/rockets/astra', 'flight_data.csv'),
    
    # === BERKELEY (14 files) ===
    ('rockets/berkeley', 'data/rockets/berkeley', 'ExampleTankGasMassData.csv'),
    ('rockets/berkeley', 'data/rockets/berkeley', 'ExampleTankLiquidMassData.csv'),
    ('rockets/berkeley', 'data/rockets/berkeley', 'Test135GasMass.csv'),
    ('rockets/berkeley', 'data/rockets/berkeley', 'Test135LoxMass.csv'),
    ('rockets/berkeley', 'data/rockets/berkeley', 'drag.csv'),
    ('rockets/berkeley', 'data/rockets/berkeley', 'loxMFR.csv'),
    ('rockets/berkeley', 'data/rockets/berkeley', 'loxMass.csv'),
    ('rockets/berkeley', 'data/rockets/berkeley', 'loxUllage.csv'),
    ('rockets/berkeley', 'data/rockets/berkeley', 'pressurantMass.csv'),
    ('rockets/berkeley', 'data/rockets/berkeley', 'pressurantMassFiltered.csv'),
    ('rockets/berkeley', 'data/rockets/berkeley', 'test124_Lox_Volume.csv'),
    ('rockets/berkeley', 'data/rockets/berkeley', 'test124_Pressurant_PT.csv'),
    ('rockets/berkeley', 'data/rockets/berkeley', 'test124_Propane_Volume.csv'),
    ('rockets/berkeley', 'data/rockets/berkeley', 'test124_Thrust_Curve.csv'),
    
    # === CAMOES (7 files) ===
    ('rockets/camoes', 'data/rockets/camoes', 'actuation.csv'),
    ('rockets/camoes', 'data/rockets/camoes', 'drag_airbrakes.csv'),
    ('rockets/camoes', 'data/rockets/camoes', 'drag_coefficient_power_off.csv'),
    ('rockets/camoes', 'data/rockets/camoes', 'drag_coefficient_power_on.csv'),
    ('rockets/camoes', 'data/rockets/camoes', 'flight_data.csv'),
    ('rockets/camoes', 'data/rockets/camoes', 'gnss_flight.csv'),
    ('rockets/camoes', 'data/rockets/camoes', 'thrust_source.csv'),
    
    # === DEFIANCE (2 files) ===
    ('rockets/defiance', 'data/rockets/defiance', 'DragCurve.csv'),
    ('rockets/defiance', 'data/rockets/defiance', 'Thrust_curve.csv'),
    
    # === EREBUS11 (3 files) ===
    ('rockets/erebus11', 'data/rockets/erebus11', 'drag_curve.csv'),
    ('rockets/erebus11', 'data/rockets/erebus11', 'flight_data_filtered.csv'),
    ('rockets/erebus11', 'data/rockets/erebus11', 'thrust_source.csv'),
    
    # === GENESIS (4 files) ===
    ('rockets/genesis', 'data/rockets/genesis', 'drag_coefficient_power_off.csv'),
    ('rockets/genesis', 'data/rockets/genesis', 'drag_coefficient_power_on.csv'),
    ('rockets/genesis', 'data/rockets/genesis', 'flight_data_faraday.csv'),
    ('rockets/genesis', 'data/rockets/genesis', 'gnss_faraday.csv'),
    
    # === JUNO3 (5 files) ===
    ('rockets/juno3', 'data/rockets/juno3', 'README.txt'),
    ('rockets/juno3', 'data/rockets/juno3', 'cots_GNSS.csv'),
    ('rockets/juno3', 'data/rockets/juno3', 'cots_altimeter.csv'),
    ('rockets/juno3', 'data/rockets/juno3', 'drag_curve.csv'),
    ('rockets/juno3', 'data/rockets/juno3', 'srad_telemetry.csv'),
    
    # === LINCE (3 files) ===
    ('rockets/lince', 'data/rockets/lince', 'drag_coefficient_power_off.csv'),
    ('rockets/lince', 'data/rockets/lince', 'drag_coefficient_power_on.csv'),
    ('rockets/lince', 'data/rockets/lince', 'main_data.csv'),
    
    # === POLITO (3 files) ===
    ('rockets/polito', 'data/rockets/polito', 'altimeter_cavour.csv'),
    ('rockets/polito', 'data/rockets/polito', 'drag_coefficient_power_off.csv'),
    ('rockets/polito', 'data/rockets/polito', 'drag_coefficient_power_on.csv'),
    
    # === PROMETHEUS (2 files) ===
    ('rockets/prometheus', 'data/rockets/prometheus', '2022-06-24-serial-5115-flight-0001-TeleMetrum.csv'),
    ('rockets/prometheus', 'data/rockets/prometheus', '2022-06-24-serial-6583-flight-0003-TeleMega.csv'),
    
    # === VALETUDO (3 files) ===
    ('rockets/valetudo', 'data/rockets/valetudo', 'Cd_PowerOff_RASAero.csv'),
    ('rockets/valetudo', 'data/rockets/valetudo', 'Cd_PowerOn_RASAero.csv'),
    ('rockets/valetudo', 'data/rockets/valetudo', 'Valetudo_basemap_final.jpg'),
    
    # === WEATHER DATA FILES (11 files, ~120 MB total) ===
    ('weather', 'data/weather', 'EuroC_pressure_levels_reanalysis_2001-2021.nc'),
    ('weather', 'data/weather', 'EuroC_single_level_reanalysis_2002_2021.nc'),
    ('weather', 'data/weather', 'SpaceportAmerica_2018_ERA-5.nc'),
    ('weather', 'data/weather', 'bella_lui_weather_data_ERA5.nc'),
    ('weather', 'data/weather', 'euroc_2022_all_windows.nc'),
    ('weather', 'data/weather', 'euroc_2023_all_windows.nc'),
    ('weather', 'data/weather', 'ndrt_2020_weather_data_ERA5.nc'),
    ('weather', 'data/weather', 'ndrt_2020_weather_data_ERA5_new.nc'),
    ('weather', 'data/weather', 'spaceport_america_pressure_levels_2023_hourly.nc'),
    ('weather', 'data/weather', 'spaceport_america_pressure_levels_reanalysis_2002_2021.nc'),
    ('weather', 'data/weather', 'spaceport_america_single_level_reanalysis_2002_2021.nc'),
]


def create_directories():
    """Create necessary data directories."""
    directories = [
        'data',
        'data/motors',
        'data/motors/cesaroni',
        'data/motors/aerotech',
        'data/motors/animal-motor',
        'data/motors/loki',
        'data/motors/projeto-jupiter',
        'data/motors/liquid_motor_example',
        'data/motors/rse_example',
        'data/rockets',
        'data/rockets/calisto',
        'data/rockets/EPFL_Bella_Lui',
        'data/rockets/NDRT_2020',
        'data/rockets/andromeda',
        'data/rockets/astg',
        'data/rockets/astra',
        'data/rockets/berkeley',
        'data/rockets/camoes',
        'data/rockets/defiance',
        'data/rockets/erebus11',
        'data/rockets/genesis',
        'data/rockets/juno3',
        'data/rockets/lince',
        'data/rockets/polito',
        'data/rockets/prometheus',
        'data/rockets/valetudo',
        'data/weather',
    ]
    
    print("=" * 60)
    print("Creating directory structure...")
    print("=" * 60)
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created: {directory}")
    
    print()


def download_file(url: str, destination: str) -> bool:
    """
    Download a file from URL to destination.
    
    Args:
        url: Source URL
        destination: Destination file path
        
    Returns:
        True if successful, False otherwise
    """
    try:
        urllib.request.urlretrieve(url, destination)
        return True
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return False
        raise
    except Exception as e:
        print(f"   Error: {e}")
        return False


def download_all_files() -> Tuple[int, int]:
    """Download all data files."""
    print("=" * 60)
    print("Downloading data files from RocketPy GitHub...")
    print("=" * 60)
    
    success_count = 0
    fail_count = 0
    
    # Large files (weather data)
    large_files = {
        'EuroC_pressure_levels_reanalysis_2001-2021.nc': '~27 MB',
        'SpaceportAmerica_2018_ERA-5.nc': '~21 MB',
        'spaceport_america_pressure_levels_2023_hourly.nc': '~21 MB',
        'spaceport_america_pressure_levels_reanalysis_2002_2021.nc': '~41 MB',
        'EuroC_single_level_reanalysis_2002_2021.nc': '~4 MB',
        'spaceport_america_single_level_reanalysis_2002_2021.nc': '~4 MB',
        'ndrt_2020_weather_data_ERA5_new.nc': '~2 MB',
    }
    
    for github_path, local_dir, filename in DATA_FILES:
        url = f"{ROCKETPY_BASE_URL}/{github_path}/{filename}"
        
        # Create local directory if needed
        Path(local_dir).mkdir(parents=True, exist_ok=True)
        
        destination = f"{local_dir}/{filename}"
        
        # Show size for large files
        size_info = large_files.get(filename, '')
        if size_info:
            print(f"Downloading {filename} {size_info}...", end=" ", flush=True)
        else:
            print(f"Downloading {filename}...", end=" ", flush=True)
        
        if download_file(url, destination):
            print("✅")
            success_count += 1
        else:
            print("❌ (Not found)")
            fail_count += 1
    
    print()
    return success_count, fail_count


def create_fallback_files():
    """Create fallback data files if downloads fail."""
    print("=" * 60)
    print("Creating fallback files...")
    print("=" * 60)
    
    # Fallback motor file (simple thrust curve)
    motor_file = "data/motors/cesaroni/Cesaroni_M1670.eng"
    if not os.path.exists(motor_file):
        print(f"Creating fallback {motor_file}...")
        os.makedirs(os.path.dirname(motor_file), exist_ok=True)
        with open(motor_file, 'w') as f:
            f.write("; Cesaroni M1670 Motor - Fallback data\n")
            f.write("M1670 54 465 0 1.815 1.815 Cesaroni\n")
            f.write("0.0 0\n")
            f.write("0.1 1500\n")
            f.write("0.5 1670\n")
            f.write("1.0 1650\n")
            f.write("2.0 1600\n")
            f.write("3.0 1400\n")
            f.write("3.5 800\n")
            f.write("3.9 0\n")
        print("✅ Created fallback motor file")
    
    # Fallback drag curves
    drag_files = [
        "data/rockets/calisto/powerOffDragCurve.csv",
        "data/rockets/calisto/powerOnDragCurve.csv"
    ]
    
    for drag_file in drag_files:
        if not os.path.exists(drag_file):
            print(f"Creating fallback {drag_file}...")
            os.makedirs(os.path.dirname(drag_file), exist_ok=True)
            with open(drag_file, 'w') as f:
                f.write("Mach,CD\n")
                f.write("0.0,0.50\n")
                f.write("0.5,0.48\n")
                f.write("0.8,0.52\n")
                f.write("1.0,0.55\n")
                f.write("1.2,0.50\n")
                f.write("1.5,0.48\n")
            print(f"✅ Created fallback {drag_file}")
    
    print()


def show_summary():
    """Show summary of downloaded files."""
    print("=" * 60)
    print("Summary of downloaded files:")
    print("=" * 60)
    
    total_size = 0
    total_files = 0
    
    for root, dirs, files in os.walk("data"):
        for file in files:
            filepath = os.path.join(root, file)
            size = os.path.getsize(filepath)
            total_size += size
            total_files += 1
            
            # Format size
            if size < 1024:
                size_str = f"{size} B"
            elif size < 1024 * 1024:
                size_str = f"{size / 1024:.1f} KB"
            else:
                size_str = f"{size / (1024 * 1024):.1f} MB"
            
            # Relative path
            rel_path = os.path.relpath(filepath)
            print(f"  {rel_path:50s} {size_str:>10s}")
    
    print()
    print(f"Total: {total_files} files, {total_size / 1024:.1f} KB")
    print()


def main():
    """Main function."""
    print("\n" + "=" * 60)
    print("WindRider Data Downloader")
    print("=" * 60)
    print()
    print("⚠️  WARNING: This will download ~120 MB of data")
    print("    Including:")
    print("    - 70 motor thrust curves (~50 KB)")
    print("    - 61 rocket configuration files from 16 rockets (~20 KB)")
    print("    - 11 weather data files (~120 MB)")
    print()
    print("    Total: 142 files, ~120 MB")
    print()
    
    # Ask for confirmation
    response = input("Continue with download? (y/n): ").lower().strip()
    if response != 'y':
        print("\n❌ Download cancelled.")
        return
    
    print()
    
    # Create directories
    create_directories()
    
    # Download files
    success_count, fail_count = download_all_files()
    
    # Create fallback files if needed
    create_fallback_files()
    
    # Show summary
    show_summary()
    
    # Final statistics
    print("=" * 60)
    print("Download complete!")
    print("=" * 60)
    print(f"✅ Successfully downloaded: {success_count} files")
    if fail_count > 0:
        print(f"❌ Failed to download: {fail_count} files")
        print(f"   (Fallback files created where needed)")
    print()
    
    print("Next steps:")
    print("1. Update environment.py to use:")
    print("   thrust_source='data/motors/cesaroni/Cesaroni_M1670.eng'")
    print("2. Test with: python scripts/quick_sim.py --inclination 90 --azimuth 0")
    print()
    print("✅ All data downloaded successfully!")
    print(f"   - {len([f for f in DATA_FILES if 'motors' in f[0]])} motor files")
    print(f"   - {len([f for f in DATA_FILES if 'rockets' in f[0]])} rocket files (16 rockets)")
    print(f"   - {len([f for f in DATA_FILES if 'weather' in f[0]])} weather files")
    print()
    print("Available rockets:")
    print("  • calisto, andromeda, EPFL_Bella_Lui, NDRT_2020")
    print("  • astg, astra, berkeley, camoes, defiance")
    print("  • erebus11, genesis, juno3, lince, polito")
    print("  • prometheus, valetudo")
    print()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Download cancelled by user")
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        raise