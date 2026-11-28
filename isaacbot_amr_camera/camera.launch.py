#!/usr/bin/env python3

# Copyright 2026 IsaacBot
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""RealSense D435i colourized depth, streamed as MJPEG for the drive interface.

A viewing stream only: nothing on the isaacbot navigates or localizes with it.

realsense2_camera runs with its colorizer filter on, so <namespace>/camera/depth/image_rect_raw
carries the depth already mapped to colours (rgb8), not 16-bit depth. Colour, IR and IMU
streams are off, and so is the driver's TF (the URDF has no camera link any more).

web_video_server serves that topic as MJPEG on 127.0.0.1:<stream_port>:
  /stream?topic=/<namespace>/camera/depth/image_rect_raw&type=mjpeg&quality=60
Loopback only, because it has no login: isaacbot-amr-drive-interface's nginx proxies /camera/ to
it behind the drive UI's login. It encodes only while a browser is watching.
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import EnvironmentVariable, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    namespace = LaunchConfiguration('namespace')
    stream_port = LaunchConfiguration('stream_port')
    camera_fps = LaunchConfiguration('camera_fps')
    depth_profile = LaunchConfiguration('depth_profile')

    # Same node name and namespace as rs_launch.py with camera_name 'camera' and
    # camera_namespace <namespace>: topics /<namespace>/camera/depth/...
    camera = Node(
        package='realsense2_camera',
        executable='realsense2_camera_node',
        name='camera',
        namespace=namespace,
        parameters=[{
            'camera_name': 'camera',
            'depth_module.depth_profile': ParameterValue([depth_profile, 'x', camera_fps], value_type=str),
            'enable_depth': True,
            'enable_color': False,
            'enable_infra1': False,
            'enable_infra2': False,
            'enable_gyro': False,
            'enable_accel': False,
            'pointcloud.enable': False,
            'align_depth.enable': False,
            # Depth -> rgb8 colour map (histogram-equalized, librealsense's default), done in the
            # driver: no extra node and no 16-bit image on the graph.
            'colorizer.enable': True,
            'publish_tf': False,
        }],
        output='screen',
    )

    streamer = Node(
        package='web_video_server',
        executable='web_video_server',
        name='camera_stream',
        namespace=namespace,
        parameters=[{
            'address': '127.0.0.1',
            'port': ParameterValue(stream_port, value_type=int),
            'server_threads': 2,
            'ros_threads': 2,
            'default_stream_type': 'mjpeg',
        }],
        output='screen',
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            'namespace',
            default_value=EnvironmentVariable('ISAACBOT_AMR_SYSTEM_NAMESPACE', default_value='')),
        DeclareLaunchArgument('stream_port', default_value='8081'),
        DeclareLaunchArgument('camera_fps', default_value='15',
                              description='Depth frame rate: 6, 15 or 30.'),
        DeclareLaunchArgument('depth_profile', default_value='424x240',
                              description='Depth resolution WxH.'),
        camera,
        streamer,
    ])
