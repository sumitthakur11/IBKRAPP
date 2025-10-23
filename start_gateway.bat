@echo off
cd clientportal.gw
start /B bin\run.bat root/conf.yaml
echo Gateway server started in background
cd ..