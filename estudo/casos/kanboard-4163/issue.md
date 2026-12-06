AUTO-ACTION "AssignColor ..." ignored when moving between column and swim lane at once

### Actual behaviour
As reported long ago [in this issue ](https://github.com/kanboard/kanboard/issues/1365)... it looks like the problem is still not addressed.
If have a project with 5 columns and 2 swimlanes. In Automatic actions I have setup a couple of "Assign a color when task is moved to a specific column"-actions. These only apply, when a task is moved within the same swimlane.
When moving a task from swimlane A / column A to Swimlane B / column B no action is triggered.

### Expected behaviour
Automatic Actions of the type "Assign a color ..." should be triggered regardless "swimlane-changes" when moving between columns. 

I'm still new to kanboard so I don't have the skills(yet) to try and fix this myself ... but maybe someone can try and point me in the right direction, where to try and fix this ?

### Steps to reproduce
Setup a project with at least 2 swimlane and setup at least on Automatic Action of the type "Assign color when moving ..."
Then move a task within the same swimlane ... color change will apply!
Move another task from swimlane A / column A to swimlane B / column B ... color change is ignored.

### Configuration
- Kanboard version: 1.2.8
- Database type and version: mysql 5.6.29
- PHP version: 7.1.19
- OS: Windows Server 2016 with IIS
- Browser: Chrome 73.0.3683.86
