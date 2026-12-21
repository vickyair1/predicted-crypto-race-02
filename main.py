import shutil,pathlib
pathlib.Path("/output").mkdir(parents=True,exist_ok=True)
shutil.copy("PREDICTED.json","/output/PREDICTED.json")
