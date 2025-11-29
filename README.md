# LLM Analysis Quiz – Flask Solver

This project implements the endpoint required for the **LLM Analysis Quiz** project.

## API

### `POST /quiz`

**Request JSON**:

```json
{
  "email": "your-email@example.com",
  "secret": "YOUR_SECRET",
  "url": "https://example.com/quiz-xxx"
}
