#!/usr/bin/env python3
"""
Deployment script for Hugging Face Spaces
This script helps prepare the application for Hugging Face Spaces deployment
"""

import os
import shutil
import subprocess
import sys

def create_hf_deployment():
    """Create Hugging Face Spaces deployment files"""
    
    print("🚀 Preparing Hugging Face Spaces deployment...")
    
    # Create deployment directory
    hf_dir = "huggingface_deployment"
    if os.path.exists(hf_dir):
        shutil.rmtree(hf_dir)
    os.makedirs(hf_dir)
    
    # Copy essential files
    essential_files = [
        "app.py",
        "epub_processor.py", 
        "epub_processing_pipeline.py",
        "audiobook_generator.py",
        "synth_batch.py"
    ]
    
    for file in essential_files:
        if os.path.exists(file):
            shutil.copy2(file, hf_dir)
            print(f"✅ Copied {file}")
        else:
            print(f"⚠️  Warning: {file} not found")
    
    # Copy directories
    dirs_to_copy = ["backends", "utils", "samples"]
    for dir_name in dirs_to_copy:
        if os.path.exists(dir_name):
            shutil.copytree(dir_name, os.path.join(hf_dir, dir_name))
            print(f"✅ Copied directory {dir_name}")
        else:
            print(f"⚠️  Warning: {dir_name} directory not found")
    
    # Copy requirements file
    shutil.copy2("requirements_hf.txt", os.path.join(hf_dir, "requirements.txt"))
    print("✅ Copied requirements.txt")
    
    # Copy README
    shutil.copy2("README_HF.md", os.path.join(hf_dir, "README.md"))
    print("✅ Copied README.md")
    
    # Create .gitignore for HF
    gitignore_content = """# Hugging Face Spaces
__pycache__/
*.pyc
*.pyo
*.pyd
.Python
env/
venv/
.venv/
pip-log.txt
pip-delete-this-directory.txt
.tox/
.coverage
.coverage.*
.cache
nosetests.xml
coverage.xml
*.cover
*.log
.git
.mypy_cache
.pytest_cache
.hypothesis

# Audio files
temp_audio/
output/
*.wav
*.mp3
*.m4a

# Model cache
.cache/
models/
checkpoints/

# Temporary files
*.tmp
*.temp
.DS_Store
Thumbs.db
"""
    
    with open(os.path.join(hf_dir, ".gitignore"), "w") as f:
        f.write(gitignore_content)
    print("✅ Created .gitignore")
    
    print(f"\n🎉 Deployment files created in '{hf_dir}' directory!")
    print("\n📋 Next steps:")
    print("1. Create a new Hugging Face Space at https://huggingface.co/new-space")
    print("2. Choose 'Gradio' as the SDK")
    print("3. Upload the contents of the 'huggingface_deployment' directory")
    print("4. Set the Space to use GPU for better performance")
    print("5. The Space will automatically build and deploy!")
    
    return hf_dir

def check_requirements():
    """Check if all required files exist"""
    required_files = [
        "app.py",
        "epub_processor.py",
        "epub_processing_pipeline.py", 
        "requirements_hf.txt",
        "README_HF.md"
    ]
    
    missing_files = []
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print("❌ Missing required files:")
        for file in missing_files:
            print(f"   - {file}")
        return False
    
    print("✅ All required files found")
    return True

if __name__ == "__main__":
    print("🎧 Russian Audiobook Studio - Hugging Face Deployment")
    print("=" * 50)
    
    if not check_requirements():
        print("\n❌ Please ensure all required files exist before deployment")
        sys.exit(1)
    
    try:
        hf_dir = create_hf_deployment()
        print(f"\n✅ Deployment preparation complete!")
        print(f"📁 Files ready in: {hf_dir}")
        
    except Exception as e:
        print(f"\n❌ Error during deployment preparation: {e}")
        sys.exit(1)
