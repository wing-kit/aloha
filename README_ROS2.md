# ALOHA ROS2 Humble - Quick Reference

## System Overview

**ALOHA**: A Low-cost Open-source Hardware System for Bimanual Teleoperation  
**Platform**: Ubuntu 22.04 LTS + ROS2 Humble Hawksbill  
**Project Website**: https://tonyzhaozh.github.io/aloha/

This is the ROS2 Humble version of the ALOHA teleoperation system.

## Quick Start (After Migration)

### 1. Environment Setup

Every terminal needs:
```bash
source /opt/ros/humble/setup.bash
source ~/interbotix_ws/install/setup.bash
conda activate aloha_ros2  # if using conda
```

Or use the setup script:
```bash
source ~/setup_aloha_ros2.sh
```

### 2. Launch the System

```bash
# Make sure robots are in sleep position first!
ros2 launch aloha 4arms_teleop.launch.py
```

### 3. Run Teleoperation

```bash
# Right arm (new terminal)
source ~/setup_aloha_ros2.sh
python3 ~/interbotix_ws/src/aloha/aloha_scripts/one_side_teleop.py right

# Left arm (new terminal)
source ~/setup_aloha_ros2.sh
python3 ~/interbotix_ws/src/aloha/aloha_scripts/one_side_teleop.py left
```

### 4. Record Data

```bash
source ~/setup_aloha_ros2.sh
cd ~/interbotix_ws/src/aloha
python3 aloha_scripts/record_episodes.py --dataset_dir <your_data_dir> --episode_idx 0
```

### 5. Visualize Data

```bash
python3 aloha_scripts/visualize_episodes.py --dataset_dir <your_data_dir> --episode_idx 0
```

### 6. Replay Episode

```bash
python3 aloha_scripts/replay_episodes.py --dataset_dir <your_data_dir> --episode_idx 0
```

### 7. Sleep Robots

```bash
python3 aloha_scripts/sleep.py
```

## Key Differences from ROS1 Version

### Launch System
- **ROS1**: XML launch files (`.launch`)
- **ROS2**: Python launch files (`.launch.py`)

### Python API
- **ROS1**: `rospy`
- **ROS2**: `rclpy`

### Build System
- **ROS1**: `catkin_make`
- **ROS2**: `colcon build`

### Topic Names
Topic names should remain the same, but verify with:
```bash
ros2 topic list
```

### Camera Driver
- **ROS1**: `usb_cam` (ROS1 version)
- **ROS2**: `usb_cam` (ROS2 port) or `v4l2_camera` or `realsense2_camera`

## File Structure

```
aloha/
├── aloha_scripts/           # Python teleoperation and data collection scripts
│   ├── constants.py         # System constants (no changes from ROS1)
│   ├── robot_utils.py       # Robot utility classes (MIGRATED to rclpy)
│   ├── one_side_teleop.py   # Single arm teleoperation (MIGRATED)
│   ├── record_episodes.py   # Data recording (MIGRATED)
│   ├── replay_episodes.py   # Episode replay (MIGRATED)
│   ├── visualize_episodes.py # Visualization (minimal changes)
│   └── sleep.py             # Robot sleep script (MIGRATED)
├── config/                  # Robot configuration files (unchanged)
├── launch/                  # Launch files
│   ├── 4arms_teleop.launch.py  # ROS2 Python launch file (NEW)
│   └── 4arms_teleop.launch     # ROS1 XML launch file (old, for reference)
├── package.xml              # ROS2 package manifest (UPDATED)
├── CMakeLists.txt           # ROS2 build configuration (UPDATED)
├── setup.py                 # Python package setup (UPDATED)
└── README.md                # Original documentation
```

## Migration Documentation

- **`ROS2_MIGRATION_EVALUATION.md`** - Complete evaluation and analysis
- **`MIGRATION_GUIDE.md`** - Step-by-step migration instructions  
- **`PYTHON_CODE_MIGRATION.md`** - Detailed Python code changes
- **`README_ROS2.md`** - This file (quick reference)

## Hardware Configuration

### Robot Arms
- 2x Interbotix wx250s (master arms)
- 2x Interbotix vx300s (puppet arms)

### Cameras
- 4x USB cameras (RealSense D405 or similar)

### USB Device Symlinks
- `/dev/ttyDXL_master_left` - Left master robot
- `/dev/ttyDXL_master_right` - Right master robot
- `/dev/ttyDXL_puppet_left` - Left puppet robot
- `/dev/ttyDXL_puppet_right` - Right puppet robot
- `/dev/CAM_HIGH` - High overhead camera
- `/dev/CAM_LOW` - Low overhead camera
- `/dev/CAM_LEFT_WRIST` - Left wrist camera
- `/dev/CAM_RIGHT_WRIST` - Right wrist camera

## Common ROS2 Commands

### Topics
```bash
ros2 topic list                           # List all topics
ros2 topic echo /topic_name              # View topic data
ros2 topic info /topic_name              # Topic information
ros2 topic hz /topic_name                # Topic frequency
```

### Nodes
```bash
ros2 node list                           # List all nodes
ros2 node info /node_name                # Node information
```

### Services
```bash
ros2 service list                        # List all services
ros2 service call /service_name ...      # Call a service
```

### Parameters
```bash
ros2 param list                          # List all parameters
ros2 param get /node_name param_name     # Get parameter value
ros2 param set /node_name param_name val # Set parameter value
```

### Bag Files (Data Recording)
```bash
# ROS2 uses rosbag2
ros2 bag record -a                       # Record all topics
ros2 bag record /topic1 /topic2          # Record specific topics
ros2 bag play bag_file                   # Play bag file
ros2 bag info bag_file                   # Show bag info
```

### Visualization
```bash
ros2 run rqt_graph rqt_graph            # Node graph
ros2 run rqt_console rqt_console        # Console output
ros2 run rqt_image_view rqt_image_view  # View camera images
ros2 run rviz2 rviz2                    # 3D visualization
```

## Building the Workspace

```bash
cd ~/interbotix_ws

# Clean build
rm -rf build/ install/ log/
colcon build --symlink-install

# Source the build
source install/setup.bash
```

## Troubleshooting Quick Fixes

### "Command not found: ros2"
```bash
source /opt/ros/humble/setup.bash
```

### "Package 'aloha' not found"
```bash
source ~/interbotix_ws/install/setup.bash
```

### "No module named 'rclpy'"
```bash
# Make sure you sourced ROS2
source /opt/ros/humble/setup.bash
```

### "Cannot find robot devices"
```bash
# Reload udev rules
sudo udevadm control --reload
sudo udevadm trigger

# Check devices
ls -la /dev/ttyDXL*
ls -la /dev/CAM_*
```

### Build errors
```bash
# Install missing dependencies
rosdep install --from-paths src --ignore-src -r -y

# Clean and rebuild
cd ~/interbotix_ws
rm -rf build/ install/ log/
colcon build --symlink-install
```

## Performance Tips

1. **USB Connections**: Avoid USB hubs for robot arms. Use direct USB 3.0 ports.
2. **Camera Bandwidth**: Maximum 2 cameras per USB hub to avoid bandwidth issues.
3. **Timing**: The system runs at 50Hz (DT=0.02s). Monitor with `ros2 topic hz /topic_name`.
4. **CPU Usage**: Monitor with `htop`. Consider real-time priorities if needed.

## Safety Notes

⚠️ **Important Safety Guidelines**:

1. **Before launching**: Ensure all robots are in sleep position
2. **Emergency stop**: Be ready to cut power if needed
3. **Clear workspace**: Ensure no obstacles in robot workspace
4. **Gripper limits**: Current limit set to 200 for gripper motors (XM430-W350)
5. **Collision risk**: Robots will collapse if torque is disabled

## Integration with ACT

To train imitation learning models:
1. Install ACT: https://github.com/tonyzhaozh/act
2. Record episodes using `record_episodes.py`
3. Train ACT model with recorded data
4. Deploy trained policy for autonomous operation

## Support and Resources

### Official Documentation
- ROS2 Humble: https://docs.ros.org/en/humble/
- Interbotix ROS2: https://docs.trossenrobotics.com/interbotix_xsarms_docs/ros_interface/ros2.html
- ALOHA Project: https://tonyzhaozh.github.io/aloha/

### Debugging
- Check topic connections: `ros2 topic list`
- Monitor node status: `ros2 node list`
- View logs: `ros2 run rqt_console rqt_console`
- Check transforms: `ros2 run tf2_tools view_frames`

### Getting Help
1. Check migration documentation in this repository
2. Review Interbotix ROS2 documentation
3. Check ROS2 Humble documentation
4. ALOHA GitHub issues

## License

BSD License - See LICENSE file

## Contributors

- Original ROS1 version: Tony Zhao (Stanford)
- ROS2 migration: [Add your name here]

---

**Status**: ROS2 Humble Migration Complete ✅

For detailed migration information, see `MIGRATION_GUIDE.md`
