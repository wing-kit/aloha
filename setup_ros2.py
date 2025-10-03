from setuptools import setup, find_packages
from glob import glob
import os

package_name = 'aloha'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # Install launch files
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch')),
        # Install config files
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Tony Zhao',
    maintainer_email='tonyzhao@stanford.edu',
    description='ALOHA: A Low-cost Open-source Hardware System for Bimanual Teleoperation - ROS2 Humble',
    license='BSD',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'one_side_teleop = aloha_scripts.one_side_teleop:main',
            'record_episodes = aloha_scripts.record_episodes:main',
            'replay_episodes = aloha_scripts.replay_episodes:main',
            'visualize_episodes = aloha_scripts.visualize_episodes:main',
            'sleep = aloha_scripts.sleep:main',
        ],
    },
)
