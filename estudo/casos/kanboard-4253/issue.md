Duplicating / Cloning project loses some data out of tasks

### Actual behaviour

I have set up a project with lots of tasks, many of which have lists of subtasks and external links to resources on the internet.

When I duplicate this project (all the checkboxes are ticked during duplication process), it duplicates the tasks, the subtasks... but not the external links.

### Expected behaviour

When duplicating a project with everything turned on, EVERYTHING should be duplicated into the new project.  Specifically, the external links on tasks should go across too.

### Steps to reproduce

1. Create a new project
2. Create a task in the project
3. Create an external link in the new task
4. Go to project configuration
5. Click "Duplicate" in the left pane
6. Turn on all the checkboxes
7. Open the task in the cloned project, notice that it does not have any external links

### Screenshots
![Screenshot from 2019-07-29 21-14-05](https://user-images.githubusercontent.com/16192343/62075772-482eeb00-b246-11e9-9623-b711aca1eef5.png)
![Screenshot from 2019-07-29 21-15-36](https://user-images.githubusercontent.com/16192343/62075773-48c78180-b246-11e9-89cf-b3cc5fc2f4ef.png)
![Screenshot from 2019-07-29 21-15-58](https://user-images.githubusercontent.com/16192343/62075775-48c78180-b246-11e9-9147-1e41bd78c23e.png)
![Screenshot from 2019-07-29 21-16-11](https://user-images.githubusercontent.com/16192343/62075777-49601800-b246-11e9-9722-2ab1b396c2a3.png)


### Logs


### Configuration

    Application version: 1.2.9
    PHP version: 7.2.20-1+0~20190710.23+debian8~1.gbp2428c5
    PHP SAPI: fpm-fcgi
    OS version: Linux 4.9.0-0.bpo.9-amd64
    Database driver: mysql
    Database version: 10.1.40-MariaDB-1~jessie
    Browser: Mozilla/5.0 (X11; Linux x86_64; rv:68.0) Gecko/20100101 Firefox/68.0
