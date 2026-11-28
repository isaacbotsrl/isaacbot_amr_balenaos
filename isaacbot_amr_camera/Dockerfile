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

# isaacbot-amr-camera: the RealSense D435i's colourized depth as an MJPEG stream for the drive
# interface (camera.launch.py). Viewing only: navigation and localization stay lidar-only.
#
# Everything comes from apt (realsense2_camera, web_video_server), so there is no workspace to
# clone or build. Kept apart from isaacbot-amr-sensors because the camera needs a privileged
# container (USB hot-plug, see start.sh "live /dev") and the sensors do not.
FROM ubuntu:26.04

ENV DEBIAN_FRONTEND=noninteractive
ENV ROS_DISTRO=lyrical

RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates curl gnupg2 locales software-properties-common \
    && rm -rf /var/lib/apt/lists/*

##################################### SSH ################################################

# Same arrangement as the other isaacbot images: root password login through an sshd_config.d
# drop-in, only the port differs - 27, because host networking shares one port space:
# platform 22, sensors 23, orchestrator 24, drive-interface 25, vda5050 26, camera 27.
RUN apt-get update && apt-get install -y --no-install-recommends openssh-server \
    && mkdir -p /var/run/sshd \
    && rm -rf /var/lib/apt/lists/*

RUN echo 'root:root' | chpasswd \
    && printf 'Port 27\nPermitRootLogin yes\nUsePAM no\n' \
       > /etc/ssh/sshd_config.d/isaacbot_amr_camera.conf

# Documentation only - host networking ignores EXPOSE.
EXPOSE 27

##########################################################################################

RUN add-apt-repository universe

RUN locale-gen en_US en_US.UTF-8 && update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8
ENV LANG=en_US.UTF-8

##################################### ROS2 install #######################################

RUN curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o /usr/share/keyrings/ros-archive-keyring.gpg
RUN echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu $(. /etc/os-release && echo $UBUNTU_CODENAME) main" | tee /etc/apt/sources.list.d/ros2.list > /dev/null

SHELL ["/bin/bash", "-c"]

# ros-base for launch and the ros2 CLI; rmw_zenoh_cpp matches isaacbot-amr-zenoh-router.
# realsense2_camera brings librealsense2 (with its udev-free USB backend).
RUN apt-get update && apt-get install -y \
    ros-${ROS_DISTRO}-ros-base \
    ros-${ROS_DISTRO}-rmw-zenoh-cpp \
    ros-${ROS_DISTRO}-realsense2-camera \
    ros-${ROS_DISTRO}-web-video-server \
    && rm -rf /var/lib/apt/lists/*

RUN echo "source /opt/ros/${ROS_DISTRO}/setup.bash" >> /root/.bashrc
RUN echo "export RMW_IMPLEMENTATION=rmw_zenoh_cpp" >> /root/.bashrc
# ros2 CLI over SSH: the Zenoh client settings start.sh writes
# (empty with ISAACBOT_AMR_ZENOH_MODE_CAMERA=peer).
RUN echo '[ -r /tmp/isaacbot_amr_zenoh_cli.env ] && . /tmp/isaacbot_amr_zenoh_cli.env' >> /root/.bashrc

WORKDIR /root

COPY camera.launch.py /opt/isaacbot_amr_camera/camera.launch.py
COPY start.sh /usr/local/bin/start.sh
COPY healthcheck.sh /usr/local/bin/healthcheck.sh
RUN chmod +x /usr/local/bin/start.sh /usr/local/bin/healthcheck.sh
CMD ["/usr/local/bin/start.sh"]
