FROM ros:jazzy-ros-base-noble

# Supported distribution baseline; exact installed versions are saved per run.
RUN apt-get update && apt-get install -y --no-install-recommends \
    ros-jazzy-ros-gz-sim ros-jazzy-ros-gz-bridge \
    python3-colcon-common-extensions python3-pytest \
    libegl1 libegl-mesa0 libgl1-mesa-dri \
    && rm -rf /var/lib/apt/lists/*

ARG SOURCE_COMMIT=""
ENV NEAI_SOURCE_COMMIT=$SOURCE_COMMIT \
    LIBGL_ALWAYS_SOFTWARE=1 \
    EGL_PLATFORM=surfaceless
COPY ros2 /workspace/ros2
COPY LICENSE-CODE.md /workspace/LICENSE-CODE.md
WORKDIR /workspace
CMD ["bash", "ros2/run_closed_loop.sh", "/output"]
