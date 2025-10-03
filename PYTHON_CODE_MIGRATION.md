# Python Code Migration Guide - ROS1 to ROS2

This document details the specific code changes needed to migrate the ALOHA Python scripts from ROS1 (rospy) to ROS2 (rclpy).

## Overview of Required Changes

All Python scripts in `aloha_scripts/` need to be updated to use ROS2 APIs. The main changes involve:

1. Import statements
2. Node initialization
3. Subscriber/Publisher creation
4. Message handling
5. Time/rate handling

## File-by-File Migration Guide

### 1. `robot_utils.py`

#### Current ROS1 Code Issues:
- Uses `rospy.init_node()`
- Uses `rospy.Subscriber()`
- Uses `rospy.Publisher()`
- Imports from `sensor_msgs.msg`
- Uses `interbotix_xs_msgs.msg`

#### Required Changes:

```python
# OLD (ROS1):
import rospy
from sensor_msgs.msg import Image, JointState
from interbotix_xs_msgs.msg import JointGroupCommand, JointSingleCommand

rospy.init_node('image_recorder', anonymous=True)
rospy.Subscriber(f"/usb_{cam_name}/image_raw", Image, callback_func)

# NEW (ROS2):
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, JointState
from interbotix_xs_msgs.msg import JointGroupCommand, JointSingleCommand

class ImageRecorder(Node):
    def __init__(self, is_debug=False):
        super().__init__('image_recorder')
        self.is_debug = is_debug
        # ... rest of initialization
        self.create_subscription(Image, f"/usb_{cam_name}/image_raw", callback_func, 10)
```

#### Detailed Migration for `ImageRecorder` class:

**Before (ROS1):**
```python
class ImageRecorder:
    def __init__(self, init_node=True, is_debug=False):
        from collections import deque
        import rospy
        from cv_bridge import CvBridge
        from sensor_msgs.msg import Image
        self.is_debug = is_debug
        self.bridge = CvBridge()
        self.camera_names = ['cam_high', 'cam_low', 'cam_left_wrist', 'cam_right_wrist']
        if init_node:
            rospy.init_node('image_recorder', anonymous=True)
        for cam_name in self.camera_names:
            # ... setup attributes
            rospy.Subscriber(f"/usb_{cam_name}/image_raw", Image, callback_func)
        time.sleep(0.5)
```

**After (ROS2):**
```python
class ImageRecorder(Node):
    def __init__(self, node_name='image_recorder', is_debug=False):
        super().__init__(node_name)
        from collections import deque
        from cv_bridge import CvBridge
        from sensor_msgs.msg import Image
        self.is_debug = is_debug
        self.bridge = CvBridge()
        self.camera_names = ['cam_high', 'cam_low', 'cam_left_wrist', 'cam_right_wrist']
        
        for cam_name in self.camera_names:
            setattr(self, f'{cam_name}_image', None)
            setattr(self, f'{cam_name}_secs', None)
            setattr(self, f'{cam_name}_nsecs', None)
            if cam_name == 'cam_high':
                callback_func = self.image_cb_cam_high
            elif cam_name == 'cam_low':
                callback_func = self.image_cb_cam_low
            elif cam_name == 'cam_left_wrist':
                callback_func = self.image_cb_cam_left_wrist
            elif cam_name == 'cam_right_wrist':
                callback_func = self.image_cb_cam_right_wrist
            else:
                raise NotImplementedError
            self.create_subscription(Image, f"/usb_{cam_name}/image_raw", callback_func, 10)
            if self.is_debug:
                setattr(self, f'{cam_name}_timestamps', deque(maxlen=50))
        time.sleep(0.5)
    
    def image_cb(self, cam_name, data):
        setattr(self, f'{cam_name}_image', self.bridge.imgmsg_to_cv2(data, desired_encoding='passthrough'))
        # ROS2 uses nanoseconds for timestamps
        stamp = data.header.stamp
        setattr(self, f'{cam_name}_secs', stamp.sec)
        setattr(self, f'{cam_name}_nsecs', stamp.nanosec)
        if self.is_debug:
            getattr(self, f'{cam_name}_timestamps').append(stamp.sec + stamp.nanosec * 1e-9)
```

#### Detailed Migration for `Recorder` class:

**Before (ROS1):**
```python
class Recorder:
    def __init__(self, side, init_node=True, is_debug=False):
        # ...
        if init_node:
            rospy.init_node('recorder', anonymous=True)
        rospy.Subscriber(f"/puppet_{side}/joint_states", JointState, self.puppet_state_cb)
        rospy.Subscriber(f"/puppet_{side}/commands/joint_group", JointGroupCommand, self.puppet_arm_commands_cb)
        rospy.Subscriber(f"/puppet_{side}/commands/joint_single", JointSingleCommand, self.puppet_gripper_commands_cb)
```

**After (ROS2):**
```python
class Recorder(Node):
    def __init__(self, side, node_name='recorder', is_debug=False):
        super().__init__(node_name)
        from collections import deque
        from sensor_msgs.msg import JointState
        from interbotix_xs_msgs.msg import JointGroupCommand, JointSingleCommand
        
        self.secs = None
        self.nsecs = None
        self.qpos = None
        self.effort = None
        self.arm_command = None
        self.gripper_command = None
        self.is_debug = is_debug
        
        self.create_subscription(JointState, f"/puppet_{side}/joint_states", self.puppet_state_cb, 10)
        self.create_subscription(JointGroupCommand, f"/puppet_{side}/commands/joint_group", self.puppet_arm_commands_cb, 10)
        self.create_subscription(JointSingleCommand, f"/puppet_{side}/commands/joint_single", self.puppet_gripper_commands_cb, 10)
        
        if self.is_debug:
            self.joint_timestamps = deque(maxlen=50)
            self.arm_command_timestamps = deque(maxlen=50)
            self.gripper_command_timestamps = deque(maxlen=50)
        time.sleep(0.1)
```

### 2. `one_side_teleop.py`

#### Required Changes:

**Before (ROS1):**
```python
from interbotix_xs_modules.arm import InterbotixManipulatorXS
from interbotix_xs_msgs.msg import JointSingleCommand

def teleop(robot_side):
    puppet_bot = InterbotixManipulatorXS(
        robot_model="vx300s", 
        group_name="arm", 
        gripper_name="gripper", 
        robot_name=f'puppet_{robot_side}', 
        init_node=True
    )
    master_bot = InterbotixManipulatorXS(
        robot_model="wx250s", 
        group_name="arm", 
        gripper_name="gripper", 
        robot_name=f'master_{robot_side}', 
        init_node=False
    )
    # ... rest of code

if __name__=='__main__':
    side = sys.argv[1]
    teleop(side)
```

**After (ROS2):**
```python
import rclpy
from interbotix_xs_modules.xs_robot.arm import InterbotixManipulatorXS
from interbotix_xs_msgs.msg import JointSingleCommand

def teleop(robot_side):
    rclpy.init()
    
    # In ROS2, the InterbotixManipulatorXS API may have changed
    # Check the latest Interbotix ROS2 documentation
    puppet_bot = InterbotixManipulatorXS(
        robot_model="vx300s", 
        group_name="arm", 
        gripper_name="gripper", 
        robot_name=f'puppet_{robot_side}'
    )
    master_bot = InterbotixManipulatorXS(
        robot_model="wx250s", 
        group_name="arm", 
        gripper_name="gripper", 
        robot_name=f'master_{robot_side}'
    )
    
    prep_robots(master_bot, puppet_bot)
    press_to_start(master_bot)
    
    ### Teleoperation loop
    gripper_command = JointSingleCommand()
    gripper_command.name = "gripper"
    
    try:
        while rclpy.ok():
            # sync joint positions
            master_state_joints = master_bot.dxl.joint_states.position[:6]
            puppet_bot.arm.set_joint_positions(master_state_joints, blocking=False)
            # sync gripper positions
            master_gripper_joint = master_bot.dxl.joint_states.position[6]
            puppet_gripper_joint_target = MASTER2PUPPET_JOINT_FN(master_gripper_joint)
            gripper_command.cmd = puppet_gripper_joint_target
            puppet_bot.gripper.core.pub_single.publish(gripper_command)
            # sleep DT
            time.sleep(DT)
    except KeyboardInterrupt:
        pass
    finally:
        puppet_bot.shutdown()
        master_bot.shutdown()
        rclpy.shutdown()

def main():
    import sys
    side = sys.argv[1] if len(sys.argv) > 1 else 'right'
    teleop(side)

if __name__=='__main__':
    main()
```

### 3. `record_episodes.py`

#### Key Changes:

1. **Node Initialization:**
```python
# OLD:
import rospy
rospy.init_node('data_recorder', anonymous=True)

# NEW:
import rclpy
rclpy.init()
node = rclpy.create_node('data_recorder')
```

2. **Using ImageRecorder and Recorder:**
```python
# OLD:
image_recorder = ImageRecorder(init_node=False, is_debug=False)
recorder_left = Recorder(side='left', init_node=False, is_debug=False)

# NEW:
# These classes now inherit from Node, so we need executor
import rclpy
from rclpy.executors import MultiThreadedExecutor

rclpy.init()
executor = MultiThreadedExecutor()

image_recorder = ImageRecorder(node_name='image_recorder', is_debug=False)
recorder_left = Recorder(side='left', node_name='recorder_left', is_debug=False)
recorder_right = Recorder(side='right', node_name='recorder_right', is_debug=False)

executor.add_node(image_recorder)
executor.add_node(recorder_left)
executor.add_node(recorder_right)

# Spin in background thread or use executor.spin_once() in loop
```

3. **Message Construction:**
```python
# JointSingleCommand message construction
# OLD:
gripper_command = JointSingleCommand(name="gripper")
gripper_command.cmd = value

# NEW (same for ROS2):
gripper_command = JointSingleCommand()
gripper_command.name = "gripper"
gripper_command.cmd = value
```

### 4. General Pattern Changes

#### Rate/Sleep
```python
# OLD (ROS1):
import rospy
rate = rospy.Rate(50)  # 50 Hz
rate.sleep()

# NEW (ROS2):
# Option 1: Use standard time.sleep (simpler)
import time
time.sleep(0.02)  # 50 Hz = 0.02s period

# Option 2: Use ROS2 Rate
from rclpy.clock import Clock
from rclpy.duration import Duration
# In node class:
self.create_timer(0.02, self.timer_callback)
```

#### Time Stamping
```python
# OLD (ROS1):
msg.header.stamp = rospy.Time.now()
current_time = rospy.get_time()

# NEW (ROS2):
msg.header.stamp = node.get_clock().now().to_msg()
current_time = node.get_clock().now().nanoseconds / 1e9
```

#### Parameters
```python
# OLD (ROS1):
param_value = rospy.get_param('~my_param', default_value)
rospy.set_param('~my_param', value)

# NEW (ROS2):
# Declare parameter in __init__
self.declare_parameter('my_param', default_value)
# Get parameter
param_value = self.get_parameter('my_param').value
# Set parameter
self.set_parameters([rclpy.parameter.Parameter('my_param', value=value)])
```

## Integration with Interbotix ROS2 API

⚠️ **IMPORTANT**: The Interbotix API may have changed between ROS1 and ROS2. You MUST:

1. Install Interbotix ROS2 packages:
   ```bash
   sudo apt install ros-humble-interbotix-xs-modules
   sudo apt install ros-humble-interbotix-xsarm-control
   ```

2. Review the updated API documentation:
   - https://docs.trossenrobotics.com/interbotix_xsarms_docs/ros_interface/ros2.html

3. Check import paths (they may have changed):
   ```python
   # ROS1:
   from interbotix_xs_modules.arm import InterbotixManipulatorXS
   
   # ROS2 (verify this):
   from interbotix_xs_modules.xs_robot.arm import InterbotixManipulatorXS
   # OR
   from interbotix_xs_modules.arm import InterbotixManipulatorXS
   ```

4. Verify method signatures - some may have changed

## Executor Pattern for Multiple Nodes

When using multiple Node instances (like ImageRecorder + multiple Recorders), use an executor:

```python
import rclpy
from rclpy.executors import MultiThreadedExecutor
import threading

def main():
    rclpy.init()
    
    # Create nodes
    image_recorder = ImageRecorder()
    recorder_left = Recorder('left', node_name='recorder_left')
    recorder_right = Recorder('right', node_name='recorder_right')
    
    # Create executor
    executor = MultiThreadedExecutor()
    executor.add_node(image_recorder)
    executor.add_node(recorder_left)
    executor.add_node(recorder_right)
    
    # Spin executor in separate thread
    executor_thread = threading.Thread(target=executor.spin, daemon=True)
    executor_thread.start()
    
    # Main logic here
    try:
        # Your main loop
        while rclpy.ok():
            # Do work
            time.sleep(DT)
    except KeyboardInterrupt:
        pass
    finally:
        executor.shutdown()
        rclpy.shutdown()
```

## Testing Strategy

1. **Start Simple**: Test basic node creation and topic subscription first
2. **Test Components**: Test each class (ImageRecorder, Recorder) independently
3. **Integration**: Test full teleoperation with one arm
4. **Full System**: Test with all 4 arms and 4 cameras
5. **Performance**: Verify timing (DT = 0.02s) is maintained

## Common Issues and Solutions

### Issue: "No module named 'rospy'"
**Solution**: Update all `import rospy` to `import rclpy`

### Issue: "create_subscription() missing required argument: 'qos_profile'"
**Solution**: Add queue size as third parameter: `create_subscription(MsgType, topic, callback, 10)`

### Issue: Node not receiving messages
**Solution**: 
- Check topic names with `ros2 topic list`
- Verify QoS settings match between publisher and subscriber
- Make sure executor is spinning (call `rclpy.spin()` or use executor)

### Issue: Interbotix API not found
**Solution**: 
- Verify ROS2 packages installed: `ros2 pkg list | grep interbotix`
- Source workspace: `source /opt/ros/humble/setup.bash`
- Check Interbotix ROS2 installation guide

## File Checklist

- [ ] `robot_utils.py` - Update ImageRecorder and Recorder classes
- [ ] `one_side_teleop.py` - Update main teleop script
- [ ] `record_episodes.py` - Update data recording
- [ ] `replay_episodes.py` - Update replay functionality
- [ ] `visualize_episodes.py` - Update visualization (may not need ROS changes)
- [ ] `sleep.py` - Update robot sleep script
- [ ] `real_env.py` - Update environment script
- [ ] `constants.py` - No changes needed (pure Python)

## Next Steps

1. Create backup of all Python files
2. Start with `robot_utils.py` as it's used by other scripts
3. Test each modified script individually
4. Use print statements / logging to debug
5. Verify with hardware once software works
