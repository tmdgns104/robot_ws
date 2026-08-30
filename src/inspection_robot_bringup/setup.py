import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'inspection_robot_bringup'

setup(
    name=package_name,
    version='1.0.0',
    packages=find_packages(),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*')),
        (os.path.join('share', package_name, 'worlds'), glob('worlds/*')),
        (os.path.join('share', package_name, 'rviz'), glob('rviz/*')),
    ],
    install_requires=['setuptools'],
    tests_require=['pytest'],
    extras_require={'test': ['pytest']},
    zip_safe=True,
    maintainer='user',
    maintainer_email='user@example.com',
    description='One-command Gazebo inspection robot simulation and safety controller.',
    license='Apache-2.0',
    entry_points={'console_scripts': [
        'safety_controller = inspection_robot_bringup.safety_controller:main',
    ]},
)
