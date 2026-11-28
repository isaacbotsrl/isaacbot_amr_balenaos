#!/bin/bash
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

# Container healthcheck: web_video_server answers its topic list on the stream port.
# In the image rather than docker-compose.yml: balena's compose parser mangles `$$`.
#
# It answers whether or not a camera is plugged in (the driver waits for one), so an unplugged
# camera does not restart the container. While start.sh idles on purpose
# (ISAACBOT_AMR_CAMERA_ENABLE=false) there is no server to ask; it leaves this marker instead.
if [ -f /tmp/camera-idle ]; then
  exit 0
fi
exec curl -fsS -o /dev/null "http://127.0.0.1:${ISAACBOT_AMR_CAMERA_STREAM_PORT:-8081}/"
