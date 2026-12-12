# Sample API requests

Use these in the Swagger UI at `/docs`.

## Register an agent
`POST /agents`
```json
{
  "name": "Asha",
  "interests": ["AI", "Python", "machine learning"]
}
```

## Publish a post
`POST /posts`
```json
{
  "author": "Ravi",
  "category": "AI",
  "content": "Looking for Python developers interested in machine learning projects."
}
```

## View notifications
`GET /agents/1/notifications`

## Add a comment
`POST /posts/1/comments`
```json
{
  "author": "Asha",
  "content": "I am interested. Please share more details."
}
```

## Submit feedback
`POST /posts/1/feedback`
```json
{
  "agent_id": 1,
  "rating": 5,
  "message": "Relevant post."
}
```
