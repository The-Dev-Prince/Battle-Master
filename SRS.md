CS 2450  ·  Software Engineering  ·  Fall 2026  ·  Assignment 1: SRS Draft 

# **Software Requirements Specification** 

DRAFT  —  Assignment 1: Project Proposal & SRS Draft 

Due Thursday, 9/24  ·  One PDF per team, submitted on Canvas 

|**Project name**|DND Battle master|
|---|---|
|**Team name**|Code for initiative|
|**Team members**|Hyrum Rohrbach|
|**Course section**|CS 2450-01|
|**Version / date**|v0.1  ·  9/22/2026|



#### **How to use this template** 

- Keep all nine chapter headings and their numbers, in this order. 

- The six assignment parts are tagged GRADED. Every one must be present and clearly labeled. The other chapters may be short (a placeholder is fine). 

- Gray italic text is guidance. Replace it with your own content and delete the guidance. 

- Delete table rows you don't need and add rows if you need more, within the limits given in each part. 

#### **Where the graded parts live** 

|**Assignment part**|**Where in this template**|**Points**|
|---|---|---|
|1  Project Proposal|2.1  (Chapter 2, Introduction)|20|
|2  Stakeholder Analysis|2.2  (Chapter 2, Introduction)|20|
|3  User Stories|4.1  (Chapter 4, User Requirements)|15|
|4  Use Case|4.2  (Chapter 4, User Requirements)|15|
|5  Functional Requirements|6.1  (Chapter 6, System Requirements<br>Specification)|15|
|6  Non-Functional Requirements|6.2  (Chapter 6, System Requirements<br>Specification)|15|
|**Total**||**100**|



Page 1 of 6 

CS 2450  ·  Software Engineering  ·  Fall 2026  ·  Assignment 1: SRS Draft 

## **1   Preface** 

_Who is this document for, and which version is it? A few lines is enough. (Not graded.)_ 

**Intended readers** _For example: your instructor, your team, and future developers of the system_ 

##### **Version history** 

|**Version**|**Date**|**Author(s)**|**What changed**|
|---|---|---|---|
|0.1|9/22|Hyrum Rohrbach|First draft|



## **2   Introduction** 

### **2.1   Project Proposal** 

**<mark>GRADED · PART 1</mark>** 20 pts  ·  half page maximum 

|**Problem statement**|DND players and dungeon masters often get swamped in papers managing<br>a battle DND Battle Master will consolidate and help organize battles|
|---|---|
|**Target users**|DND players|
|**In scope (the system**|**The system will:**|
|**WILL…)**|<br>**Manage Initiative order**|
||**ii**<br><br>**Locations of players and enemies**<br><br>**Hp of players and enemies**|
|**Out of scope (the**|**The system will not:**|
|**system will NOT…)**|<br>**Plan encounters**|
||<br>**Have every monster as a prefab**|
||<br>**Have a full playable map**|



Page 2 of 6 

CS 2450  ·  Software Engineering  ·  Fall 2026  ·  Assignment 1: SRS Draft 

### **2.2   Stakeholder Analysis** 

###### **<mark>GRADED · PART 2</mark>** 20 pts 

_List 2–3 stakeholder groups. For each, give one quote or observation that shows what they want. A real conversation or survey response is great; if that isn't practical, imagine a plausible response and write it as if you had interviewed them. Also note the elicitation method you used or would use (for example: interview, survey, observation)._ 

|**Stakeholder group**|**What they want (quote or observation)**|**Elicitation method**|
|---|---|---|
|DND Players|A visible display with visual elements ie. Health<br>bar|Survey and observation|
|Roll 20/ DND beyond|Basic monsters available for selection|interview|
|_Group 3 (optional)_|_“…”_||



## **3   Glossary** 

_Define any term a new reader might not know. Never assume shared vocabulary. (Not graded.)_ 

|**Term**|**Definition**|
|---|---|
|Initiative|Turn order in combat in DND decided by highest roll|
|DND|Dungeons and dragons|
|Roll 20/ DND beyond|The 2 largest digital DND companies|
|HP|Health points|
|DM|Dungeon master: someone who runs the DND game|



## **4   User Requirements** 

### **4.1   User Stories** 

**<mark>GRADED · PART 3</mark>** 15 pts 

_Write 3 user stories in the format “As a [role], I want [goal], so that [reason].” Each story must trace back to a stakeholder group from 2.2. For each story, add at least 1 acceptance criterion: a specific, checkable condition that must be true for the story to count as “done.”_ 

|**ID**|**User story**|**Stakeholder**<br>**group (from 2.2)**|**Acceptance criteria (at least 1 each)**|
|---|---|---|---|
|US-1|As a Player I want to see my friends<br>HP so I know who to heal|Players|If player cards show hp as a bar<br>and a percent and indicate when<br>below 25%|



Page 3 of 6 

CS 2450  ·  Software Engineering  ·  Fall 2026  ·  Assignment 1: SRS Draft 

|**ID**|**User story**|**Stakeholder**<br>**group (from 2.2)**|**Acceptance criteria (at least 1 each)**|
|---|---|---|---|
|US-2|As a DM I want a pool of monsters<br>so I can quickly add to Initiative|Players|If there are 10 monsters with all<br>stats saved|
|US-3|As a developer at DND beyond I<br>want a way to save custom<br>monsters to reflect new monsters|DND beyond|If the system has a place to<br>upload: a monsters name, stats,<br>and hp. Then be able to add it to<br>initiative|



### **4.2   Use Case** 

**<mark>GRADED · PART 4</mark>** 15 pts 

_Expand ONE of your three user stories into a full use case. This is a structured document, not a story: do not rewrite your scenario as a paragraph. Keep all of the labeled parts below._ 

|**Use case name**|Displaying HP|
|---|---|
|**Expands user story**|US-1|
|**Actor(s)**|Players and DM|
|**Precondition(s)**|There is a DND session and someone has a computer|
|**Main flow**|The numbered, step-by-step sequence when everything goes right:<br>1. The open the host app<br>2. Click add and add all players & enemies<br>3. The game battle starts and the initiative cycles<br>4. HP increases and decrease as needed|
|**Alternative / exception**<br>**flow**|If at step 4 an enemy dies it is removed from step 3|
|**Postcondition(s):**<br>**success ending**|If the initiative cycles and the HP is kept accurate for the duration of the<br>battle|
|**Postcondition(s):**<br>**failure ending**|If Initiative cycles out of order highest roll to lowest or hp is not subtracted<br>properly|



## **5   System Architecture** 

_One short paragraph: the rough shape of the system, meaning its main pieces and how they connect. Just enough to orient the reader. This is not a full design; design starts 10/20. (Not graded.)_ 

Page 4 of 6 

CS 2450  ·  Software Engineering  ·  Fall 2026  ·  Assignment 1: SRS Draft 

## **6   System Requirements Specification** 

### **6.1   Functional Requirements** 

###### **<mark>GRADED · PART 5</mark>** 15 pts  ·  4–6 requirements 

_Write each requirement in “shall” form, for example: “The system shall allow a user to search by title.” Where possible, note which user story it comes from (encouraged, not required). Each requirement should be specific enough that someone could test it._ 

|**ID**|**Requirement**|**From story**|
|---|---|---|
|FR-1|The system shall display each player and enemy’s HP as a sliding bar<br>and HP|Story 1|
|FR-2|The system shall have a bank of quick add monsters that will be shown<br>a dropdown menu|Story 2|
|FR-3|The system shall have a button to add custom monsters to the bank of<br>monsters|Story 3|
|FR-4|The system shall remove “dead” 0 hp monsters from initiative||
|FR-5|_(optional)_||
|FR-6|_(optional)_||



### **6.2   Non-Functional Requirements** 

###### **<mark>GRADED · PART 6</mark>** 15 pts  ·  exactly 3 requirements 

_Write each requirement in “shall” form with a measurable threshold (a number plus a condition), and label it Product, Organizational, or External. Product = how the system itself must behave (speed, reliability, usability, security). Organizational = comes from your team's or organization's policies and processes. External = comes from outside (laws, regulations, other systems)._ 

|**ID**|**Requirement (with measurable threshold)**|**Type**|
|---|---|---|
|NFR-1|The system imitative shall update initiative order within half a<br>second|product|
|NFR-2|The system will ship with a minimum of 10 preset monsters|product|
|NFR-3|The system shall use python for logic with an sql database|Organization|



## **7   System Models** 

_Keep this placeholder for now; formal modeling starts 10/8. (Not graded.)_ 

UML diagrams to be added — see 10/8. 

Page 5 of 6 

CS 2450  ·  Software Engineering  ·  Fall 2026  ·  Assignment 1: SRS Draft 

## **8   System Evolution** 

_List the assumptions your system depends on and any changes you already expect later. Two to four bullets is enough. (Not graded.)_ 

## **9   Appendices** 

_Detailed specifics that would clutter the main text. Keep a running “Open Questions” list here: anything your team is still unsure about. (Not graded.)_ 

##### **Appendix A — Open Questions** 

Page 6 of 6 

