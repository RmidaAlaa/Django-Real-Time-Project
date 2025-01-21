# Integration a real time connection and syncronisation with Django project  

## Table of contents
* [General info](#general-info)
* [Technologies](#technologies)
* [General setup](#general-setup)

## General info

The aim of this project is to provide backend for an industrial product.
  ### Project composed :
   * STM32 stack 
   * Django Stack : interface django for communicating with the Desktop application and web server, Depricated as the project was created to be a web interface in the starting but took another path with new features and functionalities, this stack will be updated as soon as we fix the desired features and functionalities to be run on QT using qtSignals and QTThreads.
  ### Software Architecture
    ![alt text](./images/software_architecture.png)
  
   
## Technologies
This project is created with:

  ### Software :
   * Linux
   * Python version: 3.7.3
   * gcc compiler version: 8.3.0
   * Kumulus os Version 1.0.1

  ### Hardware :
   * Waveshare IOT base board CM4 (can be replaced with a different board)
   * SIM7600G M.2 for 3G/4G/LTE communications
   * Sensors

## General setup

Follow the following steps to install and run this project:

```
$ git clone project repo
```
install script shell :
```
$ cd ~/repo/
$ chmod +x mbuild.sh
$ ./mbuild.sh
```


### django interface :
```
$ pip3 install -r requirements.txt
$ python manage.py makemigartions
$ python manage.py migrate
$ python manage.py add crontab
$ python manage.py runserver
```

