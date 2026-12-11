# CodeCraftHub

A simple REST API for tracking courses you want to learn.
Built with Python and Flask, storing data in a JSON file.

## Setup

```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install flask
python app.py
```

The API runs at http://127.0.0.1:5000

## Endpoints

|
 Method 
|
 Endpoint          
|
 Description      
|
|
--------
|
-------------------
|
------------------
|
|
 GET    
|
 /api/courses      
|
 List all courses 
|
|
 GET    
|
 /api/courses/
<
id
>
|
 Get one course   
|
|
 POST   
|
 /api/courses      
|
 Create a course  
|
|
 PUT    
|
 /api/courses/
<
id
>
|
 Update a course  
|
|
 DELETE 
|
 /api/courses/
<
id
>
|
 Delete a course  
|

Optional filter: `GET /api/courses?status=Completed`

## Course Fields

|
 Field       
|
 Description                                   
|
|
-------------
|
-----------------------------------------------
|
|
 id          
|
 Auto-generated                                
|
|
 name        
|
 Course name                                   
|
|
 description 
|
 What the course covers                        
|
|
 target_date 
|
 Format: YYYY-MM-DD                            
|
|
 status      
|
 Not Started, In Progress, or Completed        
|

## Example Requests

Create a course:

```bash
curl -X POST http://127.0.0.1:5000/api/courses \
  -H "Content-Type: application/json" \
  -d '{"name": "Docker", "description": "Containers 101", "target_date": "2026-01-31", "status": "Not Started"}'
```

Update a course's status:

```bash
curl -X PUT http://127.0.0.1:5000/api/courses/1 \
  -H "Content-Type: application/json" \
  -d '{"status": "Completed"}'
```

Delete a course:

```bash
curl -X DELETE http://127.0.0.1:5000/api/courses/1
```

## Error Responses

- `400`: invalid or missing data
- `404`: course not found