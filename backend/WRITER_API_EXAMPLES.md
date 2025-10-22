# Writer Agent API - Usage Examples

## Endpoint
```
POST /generate/writer
```

## Examples

### Example 1: Short Twitter Post
```bash
curl -X POST http://localhost:8000/api/generate/writer \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "The future of AI in software development",
    "length_preset": "short",
    "platform": "twitter"
  }'
```

**Response** (example):
```json
{
  "content": "AI is reshaping how developers work. But the best outcomes happen when humans and machines collaborate. The question isn't whether AI replaces developers—it's how we'll work together.",
  "original_content": "...",
  "platform": "twitter",
  "length_preset": "short",
  "word_count": 28,
  "word_target": "50-100",
  "within_bounds": false,
  "ai_score": 0.12,
  "detected_issues": [],
  "issues_fixed": 0,
  "needs_manual_review": false,
  "model": "claude-3-5-sonnet-20241022",
  "usage": {
    "input_tokens": 1024,
    "output_tokens": 48
  }
}
```

### Example 2: Medium LinkedIn Post
```bash
curl -X POST http://localhost:8000/api/generate/writer \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Lessons learned from scaling a startup from 10 to 100 people",
    "length_preset": "medium",
    "platform": "linkedin"
  }'
```

**Response** (example):
```json
{
  "content": "Scaled our team from 10 to 100 people in 18 months. Here's what actually worked:\n\n1. Hire people smarter than you. Seriously. We interviewed hundreds—most didn't make the cut.\n\n2. Document everything early. Once you hit 30+ people, undocumented processes become chaos.\n\n3. Over-communicate. Assume nothing. What seems obvious to leadership isn't obvious to new hires.\n\nThe hardest part? Letting go. You can't make every decision anymore. I had to accept that others would do things differently—and that was okay.\n\nWhat's been your biggest challenge scaling a team?",
  "original_content": "...",
  "platform": "linkedin",
  "length_preset": "medium",
  "word_count": 125,
  "word_target": "100-200",
  "within_bounds": true,
  "ai_score": 0.08,
  "detected_issues": [],
  "issues_fixed": 0,
  "needs_manual_review": false,
  "model": "claude-3-5-sonnet-20241022",
  "usage": {
    "input_tokens": 1248,
    "output_tokens": 142
  }
}
```

### Example 3: Long Substack Post
```bash
curl -X POST http://localhost:8000/api/generate/writer \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Why most productivity advice fails and what actually works",
    "length_preset": "long",
    "platform": "substack"
  }'
```

**Response** (example):
```json
{
  "content": "I've read every productivity book. Tried every system. Used every app. And I've learned that most productivity advice is garbage.\n\nNot because it's bad advice, but because it assumes we all work the same way. We don't.\n\nHere's what I've learned after a decade of experimentation:\n\nDon't optimize for productivity—optimize for what you care about. I spent years trying to maximize output. Wrote more, shipped faster, crashed harder. Then I realized I didn't actually care about writing 5000 words a day. I cared about writing things worth reading.\n\nSame with meetings. People say \"have fewer meetings.\" But that's not the real insight. The real insight is: have fewer pointless meetings. Some meetings are worth 3 hours. Some meetings should never exist.\n\nMonitor your energy, not your time. Your 2pm brain works differently than your 9am brain. Your Tuesday brain works differently than your Friday brain. I spent years trying to batch similar work together. Turns out, I work best when I vary my tasks based on mental energy.\n\nThere's no system that works for everyone. Stop looking for the perfect productivity system. Stop downloading the 47th to-do app. Instead, experiment with one thing at a time for 30 days. Track what changed. Keep what worked. Discard the rest.\n\nProductivity isn't about doing more. It's about doing what matters.",
  "original_content": "...",
  "platform": "substack",
  "length_preset": "long",
  "word_count": 287,
  "word_target": "200-400",
  "within_bounds": true,
  "ai_score": 0.06,
  "detected_issues": [],
  "issues_fixed": 0,
  "needs_manual_review": false,
  "model": "claude-3-5-sonnet-20241022",
  "usage": {
    "input_tokens": 1512,
    "output_tokens": 315
  }
}
```

### Example 4: Handling AI-like Content (Filter in Action)

If the generated content has AI patterns:

```json
{
  "content": "Building sustainable systems requires thoughtful architecture. Our platform serves as a testament to the power of modern tooling. By highlighting key metrics, we ensure teams can emphasize their impact.",
  "original_content": "Building sustainable systems requires thoughtful architecture. Our platform plays a vital role in enabling teams. This rich tapestry of possibilities demonstrates unprecedented potential. Observing these patterns, many have argued the importance of such frameworks. Not only does it provide benefits, but it also ensures we stay competitive.",
  "platform": "linkedin",
  "length_preset": "medium",
  "word_count": 35,
  "word_target": "100-200",
  "within_bounds": false,
  "ai_score": 0.45,
  "detected_issues": [
    "Grandiose language detected",
    "Promotional language: 'vibrant'",
    "Didactic disclaimer detected",
    "Vague attribution detected"
  ],
  "issues_fixed": 4,
  "needs_manual_review": true,
  "model": "claude-3-5-sonnet-20241022",
  "usage": {
    "input_tokens": 1024,
    "output_tokens": 89
  }
}
```

Notice:
- Original content had multiple AI patterns
- Filtered content removed the grandiose language
- `ai_score` is 0.45 (44% AI-like)
- `needs_manual_review` is `true`
- `issues_fixed` shows 4 problems were addressed

## Frontend Integration Example

```javascript
// React component example
const [lengthPreset, setLengthPreset] = useState('medium');
const [platform, setPlatform] = useState('linkedin');

const generateContent = async (topic) => {
  try {
    const response = await fetch('/api/generate/writer', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        topic,
        length_preset: lengthPreset,
        platform
      })
    });

    const data = await response.json();

    // Use the filtered content
    console.log(data.content);
    console.log(`AI Score: ${(data.ai_score * 100).toFixed(1)}%`);
    console.log(`Word Count: ${data.word_count} (target: ${data.word_target})`);

    if (data.needs_manual_review) {
      console.warn('Content needs manual review. Issues:', data.detected_issues);
    }

  } catch (error) {
    console.error('Generation failed:', error);
  }
};

return (
  <div>
    <div className="preset-buttons">
      <button onClick={() => setLengthPreset('short')}>Short</button>
      <button onClick={() => setLengthPreset('medium')}>Medium</button>
      <button onClick={() => setLengthPreset('long')}>Long</button>
    </div>
    <textarea
      onBlur={(e) => generateContent(e.target.value)}
      placeholder="Enter topic..."
    />
  </div>
);
```

## Response Field Descriptions

| Field | Type | Description |
|-------|------|-------------|
| `content` | string | Final, filtered content ready to use |
| `original_content` | string | Content before AI filtering (for reference) |
| `platform` | string | Target platform (twitter, linkedin, substack, medium) |
| `length_preset` | string | Preset used (short, medium, long) |
| `word_count` | int | Actual word count of generated content |
| `word_target` | string | Target word range (e.g., "100-200") |
| `within_bounds` | boolean | True if word count meets target range |
| `ai_score` | float | 0-1 score of AI-likeness (lower is better) |
| `detected_issues` | array | List of AI patterns detected |
| `issues_fixed` | int | Number of AI patterns removed/reduced |
| `needs_manual_review` | boolean | True if AI score > 0.5 |
| `model` | string | Claude model used |
| `usage` | object | Token usage {input_tokens, output_tokens} |

## Error Handling

### Invalid Length Preset
```bash
curl -X POST http://localhost:8000/api/generate/writer \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "...",
    "length_preset": "super_long"
  }'
```

Response (400):
```json
{
  "detail": "Invalid length preset: super_long. Must be one of ['short', 'medium', 'long']"
}
```

### Invalid Platform
Response (400):
```json
{
  "detail": "Invalid platform: tiktok"
}
```

### Generation Failed
Response (500):
```json
{
  "detail": "Content generation failed: [error message]"
}
```

## Tips for Best Results

1. **Be specific in topics**: Vague topics → vague content
   - ❌ "Technology"
   - ✓ "Why we switched from React to Svelte and what we learned"

2. **Length presets are guidance**:
   - Algorithm retries 3 times to hit targets
   - Rare cases may fall slightly outside bounds
   - Always check `within_bounds` in response

3. **Review AI score**:
   - 0-0.3: Excellent (very human-like)
   - 0.3-0.5: Good (acceptable)
   - 0.5+: Flag for manual review

4. **Use original_content**: Useful for understanding what was filtered

5. **Platform matters**: Same topic on Twitter vs LinkedIn yields very different output
   - Twitter: Concise, punchy
   - LinkedIn: Narrative-driven, engaging
   - Substack: Personal, authentic
   - Medium: Accessible, insightful

## Limits & Quotas

- No hard limit on requests per day
- Costs tracked via Anthropic API usage
- All token usage included in response

---

Happy generating! 🚀
