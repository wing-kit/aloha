#!/bin/bash
# ALOHA ROS2 Environment Setup Script
# Usage: source ~/setup_aloha_ros2.sh

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}Setting up ALOHA ROS2 environment...${NC}"

# Source ROS2 Humble
if [ -f /opt/ros/humble/setup.bash ]; then
    source /opt/ros/humble/setup.bash
    echo -e "${GREEN}✓ ROS2 Humble sourced${NC}"
else
    echo "ERROR: ROS2 Humble not found. Please install ROS2 Humble first."
    return 1
fi

# Source Interbotix workspace
if [ -f ~/interbotix_ws/install/setup.bash ]; then
    source ~/interbotix_ws/install/setup.bash
    echo -e "${GREEN}✓ Interbotix workspace sourced${NC}"
else
    echo "ERROR: Interbotix workspace not found. Please build the workspace first."
    return 1
fi

# Activate conda environment if it exists
if command -v conda &> /dev/null; then
    if conda env list | grep -q "aloha_ros2"; then
        conda activate aloha_ros2
        echo -e "${GREEN}✓ Conda environment 'aloha_ros2' activated${NC}"
    else
        echo "WARNING: Conda environment 'aloha_ros2' not found. Create it with:"
        echo "  conda create -n aloha_ros2 python=3.10"
        echo "  conda activate aloha_ros2"
        echo "  pip install torch torchvision pyquaternion pyyaml pexpect mujoco dm_control opencv-python matplotlib einops packaging h5py ipython"
    fi
fi

# Navigate to ALOHA directory
if [ -d ~/interbotix_ws/src/aloha ]; then
    cd ~/interbotix_ws/src/aloha
    echo -e "${GREEN}✓ Changed directory to ALOHA workspace${NC}"
fi

# Display ROS2 environment info
echo -e "${BLUE}Current ROS2 Environment:${NC}"
echo "  ROS_DISTRO: $ROS_DISTRO"
echo "  ROS_VERSION: $ROS_VERSION"
echo "  PWD: $(pwd)"

# Optional: Set ROS_DOMAIN_ID if needed (for multi-robot setups)
# export ROS_DOMAIN_ID=42
# echo "  ROS_DOMAIN_ID: $ROS_DOMAIN_ID"

echo -e "${GREEN}ALOHA ROS2 environment ready!${NC}"
echo ""
echo "Quick commands:"
echo "  ros2 launch aloha 4arms_teleop.launch.py    # Launch system"
echo "  python3 aloha_scripts/one_side_teleop.py right  # Right arm teleop"
echo "  python3 aloha_scripts/one_side_teleop.py left   # Left arm teleop"
echo "  ros2 topic list                             # List all topics"
echo "  ros2 node list                              # List all nodes"
