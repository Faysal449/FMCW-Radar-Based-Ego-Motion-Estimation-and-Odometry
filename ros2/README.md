# ROS2 integration (milestone v0.6)

Planned package `radarkit_ros2` (C++, `rclcpp`):

- Subscribes to `sensor_msgs/PointCloud2` (radar detections with a radial-velocity field)
- Calls `radarkit::estimate_ransac`
- Publishes `geometry_msgs/TwistWithCovarianceStamped` (ego velocity) and `nav_msgs/Odometry`
- Parameters: inlier threshold, iterations, min detections, frame ids
- Replay recorded data with `ros2 bag play` and log per-frame processing time

Keep this folder free of build artifacts; build it in a colcon workspace that links the repo root.
