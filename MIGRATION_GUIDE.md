# ALOHA ROS2 Humble Migration Guide
## Step-by-Step Instructions for Ubuntu 22.04 + ROS2 Humble

This guide provides complete step-by-step instructions to migrate the ALOHA robotic teleoperation system from ROS1 Noetic (Ubuntu 18.04/20.04) to ROS2 Humble (Ubuntu 22.04).

---

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Backup Current System](#backup-current-system)
3. [Install Ubuntu 22.04](#install-ubuntu-2204)
4. [Install ROS2 Humble](#install-ros2-humble)
5. [Install Interbotix ROS2 Packages](#install-interbotix-ros2-packages)
6. [Migrate ALOHA Package](#migrate-aloha-package)
7. [Hardware Configuration](#hardware-configuration)
8. [Build and Test](#build-and-test)
9. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Required Hardware
- Computer with at least 6 USB 3.0 ports
- 4x Interbotix robot arms (2x wx250s, 2x vx300s)
- 4x USB cameras
- Ubuntu 22.04 compatible system

### Required Knowledge
- Basic Linux command line
- ROS2 fundamentals
- Python programming

### Time Estimate
- Fresh installation: 4-6 hours
- Migration and testing: 30-50 hours total

---

## Backup Current System

### 1. Backup ROS1 Workspace
```bash
cd ~
tar -czf aloha_ros1_backup_$(date +%Y%m%d).tar.gz interbotix_ws/
```

### 2. Backup Configuration Files
```bash
# Backup udev rules
sudo cp /etc/udev/rules.d/99-fixed-interbotix-udev.rules ~/99-fixed-interbotix-udev.rules.backup

# Backup any custom configurations
cp -r ~/.bashrc ~/.bashrc.backup
```

### 3. Document Current Setup
```bash
# Save package versions
dpkg -l | grep ros > ~/ros1_packages.txt

# Save USB device serial numbers (while system is running)
ls -la /dev/ttyDXL* > ~/usb_devices.txt
ls -la /dev/CAM_* >> ~/usb_devices.txt
```

---

## Install Ubuntu 22.04

### Option A: Fresh Installation (Recommended)

1. **Download Ubuntu 22.04 LTS**
   - Get ISO from: https://ubuntu.com/download/desktop
   - Version: 22.04.x LTS (Jammy Jellyfish)

2. **Create Bootable USB**
   ```bash
   # On Linux:
   sudo dd if=ubuntu-22.04.x-desktop-amd64.iso of=/dev/sdX bs=4M status=progress
   # Replace /dev/sdX with your USB drive (check with lsblk)
   ```

3. **Install Ubuntu 22.04**
   - Boot from USB
   - Follow installation wizard
   - Choose "Erase disk and install Ubuntu" OR dual-boot if preferred
   - Complete installation and reboot

4. **Update System**
   ```bash
   sudo apt update
   sudo apt upgrade -y
   sudo apt dist-upgrade -y
   ```

### Option B: Upgrade from Ubuntu 20.04

⚠️ **Warning**: Upgrading can be risky. Fresh install is recommended.

```bash
# Update current system
sudo apt update && sudo apt upgrade -y

# Install update manager
sudo apt install update-manager-core

# Start upgrade
sudo do-release-upgrade
```

---

## Install ROS2 Humble

### 1. Set Locale
```bash
sudo apt update && sudo apt install locales
sudo locale-gen en_US en_US.UTF-8
sudo update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8
export LANG=en_US.UTF-8
```

### 2. Setup Sources
```bash
# Enable Ubuntu Universe repository
sudo apt install software-properties-common
sudo add-apt-repository universe

# Add ROS 2 GPG key
sudo apt update && sudo apt install curl -y
sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o /usr/share/keyrings/ros-archive-keyring.gpg

# Add repository to sources list
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu $(. /etc/os-release && echo $UBUNTU_CODENAME) main" | sudo tee /etc/apt/sources.list.d/ros2.list > /dev/null
```

### 3. Install ROS2 Packages
```bash
# Update package index
sudo apt update
sudo apt upgrade -y

# Install ROS2 Humble Desktop (full version with RViz, demos)
sudo apt install ros-humble-desktop -y

# Install development tools
sudo apt install ros-dev-tools -y

# Install additional packages
sudo apt install ros-humble-cv-bridge -y
sudo apt install ros-humble-image-transport -y
sudo apt install ros-humble-usb-cam -y
```

### 4. Setup Environment
```bash
# Add to .bashrc
echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc
source ~/.bashrc

# Verify installation
echo $ROS_DISTRO
# Should output: humble
```

### 5. Test ROS2 Installation
```bash
# Terminal 1:
ros2 run demo_nodes_cpp talker

# Terminal 2:
ros2 run demo_nodes_py listener
```

If you see messages being exchanged, ROS2 is installed correctly! ✅

---

## Install Interbotix ROS2 Packages

### 1. Install Interbotix Software

Follow the official Interbotix ROS2 installation guide:

```bash
# Install Interbotix ROS2 packages for X-Series Arms
sudo apt install curl
curl 'https://raw.githubusercontent.com/Interbotix/interbotix_ros_manipulators/main/interbotix_ros_xsarms/install/amd64/xsarm_amd64_install.sh' > xsarm_amd64_install.sh
chmod +x xsarm_amd64_install.sh
./xsarm_amd64_install.sh -d humble
```

### 2. Verify Interbotix Installation
```bash
# Source workspace
source ~/interbotix_ws/install/setup.bash

# Check packages
ros2 pkg list | grep interbotix

# Expected packages:
# interbotix_xs_msgs
# interbotix_xsarm_control
# interbotix_xsarm_descriptions
# ... and others
```

### 3. Update Environment Setup
```bash
# Add Interbotix workspace to .bashrc
echo "source ~/interbotix_ws/install/setup.bash" >> ~/.bashrc
source ~/.bashrc
```

---

## Migrate ALOHA Package

### 1. Create ROS2 Workspace Structure

```bash
cd ~/interbotix_ws/src

# If you haven't cloned the ALOHA repo yet:
git clone <your-aloha-repo-url> aloha

# Or copy from backup:
# cp -r /path/to/backup/aloha .
```

### 2. Replace Package Files with ROS2 Versions

```bash
cd ~/interbotix_ws/src/aloha

# Backup original files
cp package.xml package_ros1.xml.backup
cp CMakeLists.txt CMakeLists_ros1.txt.backup
cp setup.py setup_ros1.py.backup
cp launch/4arms_teleop.launch launch/4arms_teleop_ros1.launch.backup

# Replace with ROS2 versions
cp package_ros2.xml package.xml
cp CMakeLists_ros2.txt CMakeLists.txt
cp setup_ros2.py setup.py
# The new launch file is already in launch/4arms_teleop.launch.py
```

### 3. Create Resource Directory (Required for ROS2)

```bash
cd ~/interbotix_ws/src/aloha
mkdir -p resource
touch resource/aloha
```

### 4. Migrate Python Scripts

⚠️ **IMPORTANT**: Python scripts need significant changes. See `PYTHON_CODE_MIGRATION.md` for detailed instructions.

Key files to update:
- `aloha_scripts/robot_utils.py` - Update ImageRecorder and Recorder classes
- `aloha_scripts/one_side_teleop.py` - Update to use rclpy
- `aloha_scripts/record_episodes.py` - Update to use rclpy
- `aloha_scripts/replay_episodes.py` - Update to use rclpy
- `aloha_scripts/sleep.py` - Update to use rclpy

**Start with `robot_utils.py`** as it's used by other scripts.

### 5. Install Python Dependencies

```bash
# Create conda environment (optional but recommended)
conda create -n aloha_ros2 python=3.10
conda activate aloha_ros2

# Install Python packages
pip install torch torchvision
pip install pyquaternion pyyaml pexpect
pip install mujoco==2.3.7 dm_control==1.0.14
pip install opencv-python matplotlib einops packaging h5py
pip install ipython

# Note: rclpy and cv_bridge are provided by ROS2
```

---

## Hardware Configuration

### 1. Restore udev Rules

```bash
# Copy backed up udev rules
sudo cp ~/99-fixed-interbotix-udev.rules.backup /etc/udev/rules.d/99-fixed-interbotix-udev.rules

# Or recreate them following the original README instructions
# The udev rules should work the same in Ubuntu 22.04
```

### 2. Reload udev Rules

```bash
sudo udevadm control --reload
sudo udevadm trigger
```

### 3. Verify Device Symlinks

```bash
# Check robot connections
ls -la /dev/ttyDXL*
# Expected: ttyDXL_master_left, ttyDXL_master_right, ttyDXL_puppet_left, ttyDXL_puppet_right

# Check camera connections
ls -la /dev/CAM_*
# Expected: CAM_HIGH, CAM_LOW, CAM_LEFT_WRIST, CAM_RIGHT_WRIST
```

### 4. Test Cameras

```bash
# Test one camera
ros2 run usb_cam usb_cam_node_exe --ros-args \
  -p video_device:=/dev/CAM_HIGH \
  -p framerate:=60.0 \
  -p image_width:=640 \
  -p image_height:=480

# In another terminal, view the image
ros2 run rqt_image_view rqt_image_view
```

---

## Build and Test

### 1. Build the Workspace

```bash
cd ~/interbotix_ws

# Clean previous builds (if any)
rm -rf build/ install/ log/

# Build with colcon
colcon build --symlink-install

# Source the workspace
source install/setup.bash
```

### 2. Check for Build Errors

If you encounter errors:
- Check that all dependencies are installed
- Verify Python syntax in migrated files
- Check CMakeLists.txt and package.xml formatting
- See Troubleshooting section below

### 3. Test Launch File

```bash
# Source both ROS2 and workspace
source /opt/ros/humble/setup.bash
source ~/interbotix_ws/install/setup.bash

# Launch the system
ros2 launch aloha 4arms_teleop.launch.py
```

⚠️ **Important**: Make sure robots are in safe positions before launching!

### 4. Test Teleoperation

```bash
# Terminal 1: Launch system
source /opt/ros/humble/setup.bash
source ~/interbotix_ws/install/setup.bash
ros2 launch aloha 4arms_teleop.launch.py

# Terminal 2: Test right arm teleop
conda activate aloha_ros2
source /opt/ros/humble/setup.bash
source ~/interbotix_ws/install/setup.bash
cd ~/interbotix_ws/src/aloha
python3 aloha_scripts/one_side_teleop.py right

# Terminal 3: Test left arm teleop
conda activate aloha_ros2
source /opt/ros/humble/setup.bash
source ~/interbotix_ws/install/setup.bash
cd ~/interbotix_ws/src/aloha
python3 aloha_scripts/one_side_teleop.py left
```

### 5. Test Data Recording

```bash
conda activate aloha_ros2
source /opt/ros/humble/setup.bash
source ~/interbotix_ws/install/setup.bash
cd ~/interbotix_ws/src/aloha

# Record an episode
python3 aloha_scripts/record_episodes.py --dataset_dir /tmp/aloha_test --episode_idx 0

# Visualize the episode
python3 aloha_scripts/visualize_episodes.py --dataset_dir /tmp/aloha_test --episode_idx 0

# Replay the episode
python3 aloha_scripts/replay_episodes.py --dataset_dir /tmp/aloha_test --episode_idx 0
```

---

## Troubleshooting

### Build Issues

#### Error: "Could not find a package configuration file provided by 'ament_cmake'"
```bash
sudo apt install ros-humble-ament-cmake ros-humble-ament-cmake-python
```

#### Error: "No module named 'rclpy'"
```bash
# Make sure you're sourcing ROS2
source /opt/ros/humble/setup.bash
# And your workspace
source ~/interbotix_ws/install/setup.bash
```

### Runtime Issues

#### Error: "Cannot find Interbotix packages"
```bash
# Verify installation
ros2 pkg list | grep interbotix

# If missing, reinstall:
cd ~
./xsarm_amd64_install.sh -d humble
```

#### Error: "No USB devices found"
```bash
# Check permissions
ls -la /dev/ttyDXL*
ls -la /dev/CAM_*

# Reload udev rules
sudo udevadm control --reload
sudo udevadm trigger

# Check if device is connected
lsusb

# For robot arms, use Dynamixel Wizard to verify connection
```

#### Error: "Camera not streaming"
```bash
# Test camera directly
v4l2-ctl --device=/dev/CAM_HIGH --all

# Check if camera is accessible
ls -la /dev/video*

# Verify udev rules
cat /etc/udev/rules.d/99-fixed-interbotix-udev.rules
```

#### Error: "Import error: interbotix_xs_modules"
```bash
# The import path may have changed in ROS2
# Try:
from interbotix_xs_modules.xs_robot.arm import InterbotixManipulatorXS

# Or check the actual installation:
ros2 pkg prefix interbotix_xs_modules
# Then look in that directory for the correct import path
```

### Performance Issues

#### Slow teleoperation / lag
- Check CPU usage: `htop`
- Verify DT timing is maintained
- Check USB bandwidth (avoid USB hubs when possible)
- Monitor network latency if using ROS2 DDS over network

#### Camera frame drops
- Reduce framerate in launch file
- Check USB 3.0 connection
- Use maximum 2 cameras per USB hub

### ROS2 Specific Issues

#### Error: "QoS incompatibility"
```bash
# Check QoS settings
ros2 topic info /topic_name --verbose

# May need to match QoS between publisher and subscriber
```

#### Error: "No executable found"
```bash
# Rebuild with symlink
cd ~/interbotix_ws
colcon build --symlink-install

# Make sure setup.py entry_points are correct
```

---

## Verification Checklist

- [ ] Ubuntu 22.04 installed and updated
- [ ] ROS2 Humble installed (verify with `echo $ROS_DISTRO`)
- [ ] Interbotix ROS2 packages installed and working
- [ ] All 4 robot arms detected in /dev/ttyDXL*
- [ ] All 4 cameras detected in /dev/CAM_*
- [ ] Workspace builds without errors
- [ ] Launch file starts all nodes without errors
- [ ] Can teleoperate right arm
- [ ] Can teleoperate left arm
- [ ] Both arms work simultaneously
- [ ] All 4 cameras streaming
- [ ] Can record episodes
- [ ] Can replay episodes
- [ ] Can visualize episodes
- [ ] Timing performance acceptable (50Hz loop rate)

---

## Additional Resources

### Documentation
- ROS2 Humble: https://docs.ros.org/en/humble/
- ROS1 to ROS2 Migration: https://docs.ros.org/en/humble/How-To-Guides/Migrating-from-ROS1.html
- Interbotix ROS2: https://docs.trossenrobotics.com/interbotix_xsarms_docs/ros_interface/ros2.html

### Debugging Tools
```bash
# List all topics
ros2 topic list

# Echo topic data
ros2 topic echo /topic_name

# Show topic info
ros2 topic info /topic_name --verbose

# List all nodes
ros2 node list

# Show node info
ros2 node info /node_name

# List all services
ros2 service list

# Call a service
ros2 service call /service_name service_type {}

# Monitor system
ros2 run rqt_graph rqt_graph
ros2 run rqt_console rqt_console
```

---

## Post-Migration Recommendations

1. **Create a Setup Script**
   ```bash
   # Create ~/setup_aloha_ros2.sh
   #!/bin/bash
   source /opt/ros/humble/setup.bash
   source ~/interbotix_ws/install/setup.bash
   conda activate aloha_ros2
   cd ~/interbotix_ws/src/aloha
   ```

2. **Update Documentation**
   - Document any Interbotix API changes you discovered
   - Note any workarounds or modifications
   - Update your team's internal documentation

3. **Performance Testing**
   - Run extended teleoperation sessions
   - Verify 50Hz control loop is maintained
   - Test with full dataset recording

4. **Create System Backup**
   ```bash
   cd ~
   tar -czf aloha_ros2_working_$(date +%Y%m%d).tar.gz interbotix_ws/
   ```

---

## Next Steps

After successful migration:
1. Train and test with ACT (action chunking transformer)
2. Consider containerizing with Docker for easier deployment
3. Explore ROS2-specific features (composable nodes, lifecycle management)
4. Update CI/CD pipelines if applicable

---

## Support

If you encounter issues:
1. Check the evaluation document: `ROS2_MIGRATION_EVALUATION.md`
2. Review Python migration guide: `PYTHON_CODE_MIGRATION.md`
3. Consult ROS2 Humble documentation
4. Check Interbotix support forum
5. Review ALOHA project issues on GitHub

Good luck with your migration! 🚀
