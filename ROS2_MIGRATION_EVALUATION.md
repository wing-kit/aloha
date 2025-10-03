# ROS2 Humble Migration Evaluation for ALOHA

## Current State Analysis

### Current Setup
- **OS**: Ubuntu 18.04/20.04
- **ROS Version**: ROS1 Noetic
- **Build System**: Catkin
- **Package Format**: package.xml format 2 (ROS1)
- **Dependencies**:
  - `interbotix_xs_msgs`
  - `interbotix_xsarm_control`
  - ROS1 core packages: `rosbag`, `roscpp`, `tf2_ros`, `rviz`, `sensor_msgs`, `std_msgs`, `std_srvs`
  - `usb_cam` for camera streaming
  - Python packages: `rospy`, `cv_bridge`, `pyquaternion`, `pyyaml`, `rospkg`, etc.

### Hardware Components
- 4x Interbotix Robotic Arms (2x wx250s masters, 2x vx300s puppets)
- 4x USB cameras (RealSense D405 or similar)
- USB connections for all devices

## Migration to Ubuntu 22.04 + ROS2 Humble

### Target Environment
- **OS**: Ubuntu 22.04 LTS (Jammy Jellyfish)
- **ROS Version**: ROS2 Humble Hawksbill (LTS until May 2027)
- **Build System**: Colcon + ament_cmake
- **Package Format**: package.xml format 3 (ROS2)

### Key Changes Required

#### 1. System-Level Changes
- **Ubuntu Upgrade**: 18.04/20.04 → 22.04
- **Python Version**: Python 3.8 → Python 3.10 (default in Ubuntu 22.04)
- **ROS Distribution**: Noetic → Humble

#### 2. Package Manifest (package.xml)
- Update format from 2 to 3
- Change buildtool dependency from `catkin` to `ament_cmake` or `ament_python`
- Update dependencies to ROS2 equivalents:
  - `rosbag` → `rosbag2_py`
  - `roscpp` → `rclcpp`
  - `rospy` → `rclpy`
  - `tf2_ros` stays the same (available in ROS2)
  - `rviz` → `rviz2`

#### 3. Build System (CMakeLists.txt)
- Migrate from catkin to ament_cmake
- Update CMake minimum version to 3.5+
- Replace `catkin_package()` with `ament_package()`
- Update `find_package()` calls for ROS2

#### 4. Python Package Structure
- Update `setup.py` for ROS2 compatibility
- Change imports from `rospy` to `rclpy`
- Update node initialization patterns
- Replace ROS1 topics/services/actions with ROS2 equivalents

#### 5. Launch Files
- Convert XML launch files to Python launch files
- ROS1: `.launch` (XML) → ROS2: `.launch.py` (Python)
- Update launch syntax and node declarations

#### 6. Code Changes Required

##### Python Scripts Migration (`aloha_scripts/`)
- **Import Changes**:
  ```python
  # ROS1
  import rospy
  from sensor_msgs.msg import Image, JointState
  
  # ROS2
  import rclpy
  from rclpy.node import Node
  from sensor_msgs.msg import Image, JointState
  ```

- **Node Initialization**:
  ```python
  # ROS1
  rospy.init_node('node_name', anonymous=True)
  
  # ROS2
  rclpy.init()
  node = Node('node_name')
  ```

- **Subscribers**:
  ```python
  # ROS1
  rospy.Subscriber("/topic", Image, callback)
  
  # ROS2
  node.create_subscription(Image, "/topic", callback, 10)
  ```

- **Publishers**:
  ```python
  # ROS1
  pub = rospy.Publisher('/topic', JointSingleCommand, queue_size=10)
  pub.publish(msg)
  
  # ROS2
  pub = node.create_publisher(JointSingleCommand, '/topic', 10)
  pub.publish(msg)
  ```

- **Time/Sleep**:
  ```python
  # ROS1
  time.sleep(DT)
  
  # ROS2
  import time
  time.sleep(DT)  # Can still use standard time.sleep
  # OR use ROS time:
  node.get_clock().sleep_for(Duration(seconds=DT))
  ```

### Critical Dependencies Assessment

#### 1. Interbotix Robot Support
**STATUS**: ✅ **SUPPORTED**
- Interbotix provides ROS2 support for their X-Series arms
- Repository: `interbotix_ros_manipulators` (ROS2 branch)
- Installation: https://docs.trossenrobotics.com/interbotix_xsarms_docs/ros_interface/ros2.html
- Supports Humble on Ubuntu 22.04
- Packages available:
  - `interbotix_xs_msgs` (ROS2 version)
  - `interbotix_xsarm_control` (ROS2 version)
  - Python API: `interbotix_xs_modules` (ROS2 compatible)

#### 2. Camera Driver
**ISSUE**: ⚠️ **NEEDS REPLACEMENT**
- `usb_cam` (ROS1) → `usb_cam` (ROS2 port available) or `camera_ros`
- ROS2 alternatives:
  - `usb_cam` (ROS2 port): https://github.com/ros-drivers/usb_cam/tree/ros2
  - `v4l2_camera`: ROS2 native camera driver
  - For RealSense cameras: `realsense2_camera` (ROS2 version available)

#### 3. CV Bridge
**STATUS**: ✅ **SUPPORTED**
- `cv_bridge` available in ROS2 Humble
- API mostly unchanged

### Migration Strategy

#### Option 1: Clean Migration (Recommended)
1. Set up fresh Ubuntu 22.04 system
2. Install ROS2 Humble
3. Install Interbotix ROS2 packages
4. Migrate package files and code
5. Test incrementally

#### Option 2: Dual-Boot During Transition
1. Keep ROS1 system operational
2. Set up Ubuntu 22.04 + ROS2 on separate partition/machine
3. Migrate and test in parallel
4. Switch when validated

#### Option 3: Using ros1_bridge (Temporary)
1. Install both ROS1 and ROS2
2. Use `ros1_bridge` for gradual migration
3. Migrate components one at a time
4. **NOT RECOMMENDED** for long-term use

### Estimated Migration Effort

| Component | Complexity | Estimated Time |
|-----------|-----------|----------------|
| System installation | Low | 2-4 hours |
| Package.xml update | Low | 30 minutes |
| CMakeLists.txt update | Medium | 1-2 hours |
| Launch file conversion | Medium | 2-3 hours |
| Python code migration | Medium-High | 8-16 hours |
| Testing & debugging | High | 16-24 hours |
| **Total** | - | **30-50 hours** |

### Risks and Mitigation

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| Interbotix API changes | Medium | High | Review ROS2 API docs, test thoroughly |
| Camera driver issues | Medium | Medium | Test multiple camera drivers, use RealSense native |
| Timing/synchronization | Low | Medium | Validate DT timing in ROS2 |
| USB device handling | Low | Low | udev rules should work unchanged |
| Python API incompatibilities | Medium | High | Comprehensive testing of teleoperation |

### Migration Prerequisites

1. **Hardware Access**: Need physical access to robots and cameras for testing
2. **Backup**: Complete backup of current working ROS1 system
3. **Documentation**: Interbotix ROS2 documentation review
4. **Time**: Allocate sufficient testing time
5. **Rollback Plan**: Ability to revert to ROS1 if needed

### Testing Checklist

- [ ] ROS2 installation verified
- [ ] All 4 robot arms detected and initialized
- [ ] All 4 cameras streaming
- [ ] Teleoperation functional (one arm)
- [ ] Teleoperation functional (both arms)
- [ ] Data recording working
- [ ] Data playback working
- [ ] Gripper control accurate
- [ ] Camera synchronization acceptable
- [ ] Performance meets requirements (DT = 0.02s = 50Hz)

### Next Steps

1. **Immediate**: Set up test environment with Ubuntu 22.04 + ROS2 Humble
2. **Short-term**: Migrate package files and create ROS2 versions
3. **Medium-term**: Convert Python scripts to ROS2
4. **Long-term**: Full system testing and validation

### References

- ROS2 Humble Documentation: https://docs.ros.org/en/humble/
- ROS1 to ROS2 Migration Guide: https://docs.ros.org/en/humble/How-To-Guides/Migrating-from-ROS1.html
- Interbotix ROS2 Docs: https://docs.trossenrobotics.com/interbotix_xsarms_docs/ros_interface/ros2.html
- Launch File Migration: https://docs.ros.org/en/humble/How-To-Guides/Migrating-Launch-Files.html

## Recommendation

**PROCEED WITH MIGRATION** to Ubuntu 22.04 + ROS2 Humble

### Rationale:
1. ✅ All critical dependencies (Interbotix, cameras) have ROS2 support
2. ✅ Ubuntu 22.04 + ROS2 Humble provides LTS until 2027
3. ✅ ROS1 Noetic EOL approaching (Ubuntu 20.04 support ending)
4. ✅ Migration is feasible with moderate effort (~30-50 hours)
5. ✅ Future-proofs the system for ongoing development

### Critical Success Factors:
- Thorough testing of robot control timing
- Validation of camera synchronization
- Complete testing of teleoperation workflow
- Documentation of any API changes from Interbotix
