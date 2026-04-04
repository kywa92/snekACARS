# Python Installation Guide for snekACARS

## Installing Python on Windows

### Step 1: Download Python

1. Go to the official Python website: **https://www.python.org/downloads/**

2. Click the **"Download Python 3.x.x"** button (get the latest version, must be 3.8 or higher)
   - At the time of writing, Python 3.12 is the latest stable version
   - Any version from 3.8 onwards will work

3. The download will be a file named something like: `python-3.12.x-amd64.exe`

### Step 2: Run the Installer

1. **Double-click** the downloaded installer file

2. **IMPORTANT:** On the first screen, check these boxes:
   - ✅ **"Add python.exe to PATH"** ← This is CRITICAL!
   - ✅ "Install launcher for all users" (optional but recommended)

   ![Example of installer first screen]
   ```
   ┌─────────────────────────────────────────┐
   │  Install Python 3.12.x                  │
   ├─────────────────────────────────────────┤
   │                                         │
   │  ☑ Install launcher for all users      │
   │  ☑ Add python.exe to PATH              │  ← CHECK THIS!
   │                                         │
   │  [ Install Now ]  [ Customize ]        │
   └─────────────────────────────────────────┘
   ```

3. Click **"Install Now"** (recommended) or "Customize installation" if you want to change the install location

4. Wait for the installation to complete (this may take a few minutes)

5. When complete, you'll see a "Setup was successful" message

6. Click **"Close"**

### Step 3: Verify Python Installation

1. Open **Command Prompt** or **PowerShell**:
   - Press `Win + R`
   - Type `cmd` and press Enter
   - Or search for "Command Prompt" in the Start menu

2. Type the following command and press Enter:
   ```bash
   python --version
   ```

3. You should see output like:
   ```
   Python 3.12.1
   ```

4. Also verify pip (Python package installer) is installed:
   ```bash
   pip --version
   ```

5. You should see output like:
   ```
   pip 23.3.1 from C:\Users\...\Python312\lib\site-packages\pip (python 3.12)
   ```

### If Python is Not Recognized

If you get an error like `'python' is not recognized as an internal or external command`, it means Python was not added to PATH.

**Fix Option 1 - Reinstall:**
1. Uninstall Python from Control Panel → Programs and Features
2. Reinstall and make sure to check "Add python.exe to PATH"

**Fix Option 2 - Add to PATH Manually:**
1. Search for "Environment Variables" in Windows Start menu
2. Click "Edit the system environment variables"
3. Click "Environment Variables" button
4. Under "System variables", find "Path" and click "Edit"
5. Click "New" and add: `C:\Users\YourUsername\AppData\Local\Programs\Python\Python312\`
6. Click "New" again and add: `C:\Users\YourUsername\AppData\Local\Programs\Python\Python312\Scripts\`
7. Click OK on all dialogs
8. **Close and reopen Command Prompt** and try again

## Installing snekACARS Dependencies

Once Python is installed and verified:

### Step 1: Navigate to Project Folder

```bash
cd C:\Users\wini7\PycharmProjects\snekACARS
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- PyQt6 (GUI framework)
- SimConnect (MSFS interface)
- requests (HTTP client)
- beautifulsoup4 (HTML parsing)
- lxml (XML/HTML parser)
- persist-queue (persistent queue)
- python-dateutil (date utilities)

The installation may take 2-5 minutes depending on your internet speed.

### Step 3: Verify Installation

```bash
python test_imports.py
```

You should see all green checkmarks (✓) indicating all dependencies are installed correctly.

### Common Installation Issues

#### Issue: "pip is not recognized"

**Solution:**
- Ensure you checked "Add python.exe to PATH" during installation
- Or manually add Python Scripts folder to PATH (see above)

#### Issue: "Could not find a version that satisfies the requirement"

**Solution:**
- Update pip first: `python -m pip install --upgrade pip`
- Then try again: `pip install -r requirements.txt`

#### Issue: SimConnect installation fails

**Solution:**
SimConnect requires Windows. If you see errors:
```bash
pip install SimConnect --no-cache-dir
```

If still failing, try:
```bash
pip install https://github.com/odwdinc/Python-SimConnect/archive/master.zip
```

#### Issue: "Permission denied" or "Access denied"

**Solution:**
- Run Command Prompt as Administrator
- Or install in user space: `pip install --user -r requirements.txt`

#### Issue: Multiple Python versions installed

**Solution:**
Be explicit about which Python to use:
```bash
python3 --version
python3 -m pip install -r requirements.txt
```

Or use the full path:
```bash
C:\Users\wini7\AppData\Local\Programs\Python\Python312\python.exe -m pip install -r requirements.txt
```

## Alternative: Using Virtual Environment (Recommended)

Using a virtual environment keeps dependencies isolated:

### Step 1: Create Virtual Environment

```bash
cd C:\Users\wini7\PycharmProjects\snekACARS
python -m venv venv
```

### Step 2: Activate Virtual Environment

**Windows Command Prompt:**
```bash
venv\Scripts\activate.bat
```

**Windows PowerShell:**
```bash
venv\Scripts\Activate.ps1
```

You'll see `(venv)` appear at the start of your command prompt.

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Run Application

```bash
python main.py
```

### Step 5: Deactivate (when done)

```bash
deactivate
```

**Note:** You'll need to activate the virtual environment every time before running the app.

## Quick Reference Card

```
┌─────────────────────────────────────────────────────────────┐
│                  snekACARS - Quick Commands                  │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Check Python:           python --version                   │
│  Check pip:              pip --version                      │
│  Navigate to project:    cd C:\Users\wini7\...\snekACARS   │
│  Install dependencies:   pip install -r requirements.txt    │
│  Test installation:      python test_imports.py            │
│  Run application:        python main.py                     │
│                                                             │
│  Create venv:            python -m venv venv               │
│  Activate venv:          venv\Scripts\activate.bat         │
│  Deactivate venv:        deactivate                        │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

## Complete Installation Checklist

- [ ] Download Python 3.8+ from python.org
- [ ] Run installer with "Add python.exe to PATH" checked
- [ ] Verify Python: `python --version`
- [ ] Verify pip: `pip --version`
- [ ] Navigate to snekACARS folder
- [ ] Install dependencies: `pip install -r requirements.txt`
- [ ] Test imports: `python test_imports.py` (all green checkmarks)
- [ ] Install Microsoft Flight Simulator 2020/2024
- [ ] Start MSFS and load into a flight
- [ ] Run snekACARS: `python main.py`
- [ ] Login with credentials
- [ ] Verify SimConnect shows "Connected"

## Next Steps

Once Python is installed and dependencies are ready:

1. Read **QUICKSTART.md** for usage instructions
2. Start MSFS and load into a flight
3. Run `python main.py`
4. Login and start monitoring your flight!

## Getting Help

If you encounter issues:

1. Make sure Python 3.8+ is installed: `python --version`
2. Make sure pip is working: `pip --version`
3. Try updating pip: `python -m pip install --upgrade pip`
4. Check Python is in PATH (see "Fix Option 2" above)
5. Try running as Administrator
6. Consider using a virtual environment (see above)

## System Requirements

- **OS:** Windows 10/11 (required for SimConnect)
- **Python:** 3.8 or higher
- **RAM:** 4GB minimum (8GB recommended)
- **Disk:** 500MB free space
- **MSFS:** Microsoft Flight Simulator 2020 or 2024
- **Internet:** Required for authentication and data upload
