from setuptools import setup
setup(name='douyin-creator-library',version='1.0.0',packages=['douyin_creator_library'],python_requires='>=3.9',
      package_data={'douyin_creator_library':['*.json','*.csv']},
      entry_points={'console_scripts':['douyin-creator-library=douyin_creator_library.runner:cli']})
