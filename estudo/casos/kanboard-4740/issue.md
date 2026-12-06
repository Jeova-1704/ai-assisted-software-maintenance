"Close all tasks of this column" does not apply for all swimlanes

### Actual behaviour

When I click on `Close all tasks of this column`, KanBoard only closes **ALL** tasks from the **first** swimlane.


### Expected behaviour

As the menu message suggests, I'm expecting **ALL** tasks to be closed over **ALL** swimlanes.

### Steps to reproduce

Simply having some tasks in multiple swimlanes.

### Screenshots

![image](https://user-images.githubusercontent.com/28844182/109158935-4efc4780-7774-11eb-9cfd-1fe7a4c29d40.png)
![image](https://user-images.githubusercontent.com/28844182/109158985-5facbd80-7774-11eb-800f-ddfbb63586bf.png)
![image](https://user-images.githubusercontent.com/28844182/109159033-6dfad980-7774-11eb-8288-3b9fb2e887ab.png)

### Logs

No log.

### Configuration

- Kanboard version: 1.2.18
- Database type and version: mysql-community-server-5.7.32
- PHP version: 7.3.4
- OS: CentOS Linux release 7.9.2009 (Core)
- Browser: Google Chrome Version 81.0.4044.138 (Build officiel) (64 bits)

### Another informations

I constated another strange behaviour. When I charge the page of board, I have no line containing column titles :
![image](https://user-images.githubusercontent.com/28844182/109160701-6b997f00-7776-11eb-9ad9-3d07b29e31f9.png)

But when I collapse and uncollapse the swilane, the titles line appears :
![image](https://user-images.githubusercontent.com/28844182/109161035-e367a980-7776-11eb-9998-c6b35979a4ca.png)

So, I would find logical that :
- we have a main line containing titles where we can close ALL tasks over ALL swimlanes
- we have a dedicated titles line per swimlane where we can close ALL tasks from the same swimlane
