#!/usr/bin/env python3
"""
Requirements Installer for Multi-Cloud AI Scheduler
Automatically installs all required packages
"""

import sys
import subprocess
import pkg_resources
import platform
import os

def get_requirements():
    """Return the list of required packages with versions."""
    requirements = [
        "streamlit>=1.28.0",
        "pandas>=2.0.0",
        "numpy>=1.24.0",
        "scikit-learn>=1.3.0",
        "matplotlib>=3.7.0",
        "seaborn>=0.12.0",
        "plotly>=5.17.0"
    ]
    return requirements

def is_package_installed(package_name):
    """Check if a package is already installed."""
    try:
        # Extract package name (remove version specifiers)
        pkg_name = package_name.split('>')[0].split('<')[0].split('=')[0].strip()
        pkg_resources.get_distribution(pkg_name)
        return True
    except pkg_resources.DistributionNotFound:
        return False
    except Exception:
        return False

def install_package(package):
    """Install a single package using pip."""
    try:
        print(f"🔧 Installing {package}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package, "--quiet"])
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install {package}: {e}")
        return False
    except Exception as e:
        print(f"❌ Error installing {package}: {e}")
        return False

def upgrade_pip():
    """Upgrade pip to the latest version."""
    try:
        print("🔄 Upgrading pip...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "pip", "--quiet"])
        return True
    except Exception as e:
        print(f"⚠️ Could not upgrade pip: {e}")
        return False

def check_python_version():
    """Check if Python version is compatible."""
    required_version = (3, 8)
    current_version = sys.version_info[:2]
    
    if current_version < required_version:
        print(f"❌ Python {required_version[0]}.{required_version[1]}+ is required.")
        print(f"   Current version: {sys.version}")
        return False
    return True

def create_virtual_env():
    """Create and activate virtual environment (optional)."""
    print("💡 Tip: Consider using a virtual environment:")
    print("    python -m venv venv")
    print("    source venv/bin/activate  # On Windows: venv\\Scripts\\activate")
    print()

def main():
    """Main installation function."""
    print("=" * 60)
    print("Multi-Cloud AI Scheduler - Requirements Installer")
    print("=" * 60)
    print(f"Python Version: {sys.version}")
    print(f"Platform: {platform.platform()}")
    print()
    
    # Check Python version
    if not check_python_version():
        return
    
    # Suggest virtual environment
    create_virtual_env()
    
    # Upgrade pip first
    upgrade_pip()
    
    # Get requirements
    requirements = get_requirements()
    
    print(f"📦 Found {len(requirements)} packages to install:")
    for req in requirements:
        print(f"   • {req}")
    print()
    
    # Ask for confirmation
    response = input("Proceed with installation? (y/n): ").strip().lower()
    if response not in ['y', 'yes']:
        print("❌ Installation cancelled.")
        return
    
    print()
    print("🚀 Starting installation...")
    print("-" * 40)
    
    # Track installation results
    success_count = 0
    failed_packages = []
    
    # Install each package
    for package in requirements:
        # Check if already installed
        if is_package_installed(package):
            print(f"✅ {package} is already installed")
            success_count += 1
            continue
        
        # Install package
        if install_package(package):
            success_count += 1
            print(f"✅ Successfully installed {package}")
        else:
            failed_packages.append(package)
        print()
    
    # Print summary
    print("=" * 60)
    print("📊 Installation Summary:")
    print(f"   ✅ Successfully installed: {success_count}/{len(requirements)}")
    
    if failed_packages:
        print(f"   ❌ Failed packages: {', '.join(failed_packages)}")
        print()
        print("💡 Troubleshooting tips:")
        print("   1. Try running as administrator/root")
        print("   2. Check your internet connection")
        print("   3. Try: pip install --upgrade pip setuptools wheel")
        print("   4. Manual install: pip install package_name")
    else:
        print("   🎉 All packages installed successfully!")
    
    print()
    print("📋 Next steps:")
    print("   1. Place your CSV file in: data/job_info_df.csv")
    print("   2. Run the application: streamlit run streamlit_app.py")
    print("=" * 60)

def verify_installation():
    """Verify that all packages are properly installed."""
    print()
    print("🔍 Verifying installation...")
    print("-" * 40)
    
    requirements = get_requirements()
    all_installed = True
    
    for package in requirements:
        pkg_name = package.split('>')[0].split('<')[0].split('=')[0].strip()
        if is_package_installed(pkg_name):
            print(f"✅ {pkg_name} - OK")
        else:
            print(f"❌ {pkg_name} - NOT INSTALLED")
            all_installed = False
    
    if all_installed:
        print()
        print("🎉 All verifications passed! Ready to run the application.")
    else:
        print()
        print("⚠️ Some packages failed verification.")
        print("   Try running this script again or install manually.")
    
    return all_installed

if __name__ == "__main__":
    try:
        main()
        
        # Ask for verification
        print()
        response = input("Verify installation? (y/n): ").strip().lower()
        if response in ['y', 'yes']:
            verify_installation()
        
        print()
        print("✨ Installation process completed!")
        print("   Run 'streamlit run streamlit_app.py' to start the application.")
        
    except KeyboardInterrupt:
        print("\n\n⚠️ Installation interrupted by user.")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")