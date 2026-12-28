# Week 04 - Web Interface

Student: Maram Alnouti

## Run
    pip install -r requirements.txt
    python -m uvicorn backend.main:app --reload

Open http://127.0.0.1:8000/ui
A user must exist before adding an issue (POST /users in /docs).

## Screenshots
Note: the interface design was updated after these screenshots. The features are the same.
### Create an issue
![Create](1_create.png)
### Validation error
![Error](2_error.png)
### Edit and change status
![Update](3_update.png)
### Search
![Search](4_search.png)
### Filter by status
![Filter](5_filter.png)
### Empty result
![Empty](6_empty.png)
### Narrow screen
![Mobile](7_mobile.png)