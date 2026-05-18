"""ament_python setup for laser_listener_pkg."""
from glob import glob
from setuptools import setup

package_name = "laser_listener_pkg"

setup(
    name=package_name,
    version="0.1.0",
    packages=[package_name],
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        ("share/" + package_name + "/launch", glob("launch/*.launch.py")),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="RoboCopilot-X",
    maintainer_email="maintainers@robocopilot.dev",
    description="Logs the closest LaserScan range.",
    license="Apache-2.0",
    tests_require=["pytest"],
    entry_points={
        "console_scripts": ["laser_listener = laser_listener_pkg.laser_listener:main"],
    },
)