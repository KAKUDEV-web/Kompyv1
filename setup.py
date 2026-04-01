import os	
from setuptools import setup

setup(
    name='kompy',
    version='1.0.0',
    description='KOMPY v1.0 - A beginner-friendly, English-like programming language',
    long_description=open('README.md').read() if os.path.exists('README.md') else 'KOMPY v1.0 by Animesh Bora',
    long_description_content_type='text/markdown',
    author='Animesh Bora',
    author_email='kaku_dev@example.com',  # Optional: replace with your email
    url='https://github.com/kaku-dev/kompy',  # Optional: your GitHub repo
    py_modules=['kompy'],
    python_requires='>=3.6',
    entry_points={
        'console_scripts': [
            'kompy=kompy:main',  # This creates the 'kompy' command!
        ],
    },
    license='MIT',
    classifiers=[
        'Programming Language :: Python :: 3',
        'License :: OSI Approved :: MIT License',
        'Operating System :: OS Independent',
        'Development Status :: 4 - Beta',
        'Intended Audience :: Developers',
        'Topic :: Software Development :: Interpreters',
    ],
    keywords='programming language interpreter beginner kompy',
)
