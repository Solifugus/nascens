# Data Generation Scaling Guide

## Overview

The Nascens training system now supports efficient large-scale data generation through:
- **Batch parallel processing** - Generate multiple examples concurrently
- **Progress tracking** - Real-time progress and success rate monitoring
- **Cost estimation** - Upfront estimates of API costs and time
- **Error handling** - Graceful failure recovery with batch exceptions
- **Flexible scaling** - Multiple predefined scale configurations

## Batch Generation Features

### Stage1Generator

Enhanced `generate_dataset()` method:
```python
async def generate_dataset(
    num_conversations: Optional[int] = None,
    num_stories: Optional[int] = None,
    batch_size: int = 10  # NEW: Concurrent API calls
)
```

**Features**:
- Parallel generation with configurable batch size (default: 10 concurrent calls)
- Cost estimation: ~$0.01 per example with gpt-4o-mini
- Time estimation based on batch size and API speed
- Progress tracking with success rate
- Exception handling that doesn't stop entire generation

### Stage2Generator

Enhanced `generate_dataset()` method:
```python
async def generate_dataset(
    lessons_per_subtopic: Optional[int] = None,
    batch_size: int = 10  # NEW: Concurrent API calls
)
```

**Features**:
- Parallel curriculum generation across all topics/subtopics
- Cost estimation: ~$0.02 per lesson with gpt-4
- Automatic topic breakdown in progress
- More expensive but higher quality lessons

## Scaling Configurations

### Data Scale Presets

Located in `config/paradigm.yaml` or custom paradigm files:

#### research_poc (Default - Current)
```yaml
data_scale:
  mode: "research_poc"
  research_poc:
    stage1_conversations: 100
    stage1_stories: 20
    stage2_lessons_per_subtopic: 1
    total_examples: "~170"
    cost_estimate: "$1-5"
    training_time: "~10-15 minutes"
```

**Use**: Pipeline validation, quick experiments

#### dev_scale (NEW)
```yaml
data_scale:
  mode: "dev_scale"
  dev_scale:
    stage1_conversations: 1000
    stage1_stories: 100
    stage2_lessons_per_subtopic: 3
    total_examples: "~1,250"
    cost_estimate: "$10-20"
    training_time: "~1-2 hours"
```

**Use**: Testing scaled generation, development validation
**Config file**: `config/paradigm_dev.yaml`

#### medium_scale
```yaml
data_scale:
  mode: "medium_scale"
  medium_scale:
    stage1_conversations: 10000
    stage1_stories: 1000
    stage2_lessons_per_subtopic: 10
    total_examples: "~16,000"
    cost_estimate: "$100-300"
    training_time: "~6-12 hours"
```

**Use**: Serious experiments, publication-worthy results

#### large_scale
```yaml
data_scale:
  mode: "large_scale"
  large_scale:
    stage1_conversations: 100000
    stage1_stories: 10000
    stage2_lessons_per_subtopic: 50
    total_examples: "~160,000"
    cost_estimate: "$1,000-3,000"
    training_time: "days to week"
```

**Use**: Production-ready agents, strong reasoning capability

## Usage Examples

### Using Default Paradigm (research_poc)

```bash
# Quick test with 100 conversations
python -m src.orchestrator.pipeline --stage 1 --identity neutral --preset quick
```

### Using dev_scale Paradigm (1000 conversations)

```bash
# Test batch generation with 1k examples
python -m src.orchestrator.pipeline --stage 1 --identity neutral \
  --paradigm config/paradigm_dev.yaml
```

**Expected output:**
```
Generating Stage 1 training data for Nascens:
  - Identity: neutral (I/me)
  - 1,000 conversations
  - 100 story sessions
  - Batch size: 10 concurrent API calls

📊 Estimates:
   Cost: ~$11.00 (OpenAI API)
   Time: ~5.5 minutes

🔄 Generating conversations...
  Conversations: 10/1000 (10 successful)...
  Conversations: 20/1000 (20 successful)...
  ...
✓ Completed 1000/1000 conversations (300 with cross-contamination)
```

### Using medium_scale (10k conversations)

First, create or modify paradigm config:
```bash
cp config/paradigm.yaml config/paradigm_medium.yaml
# Edit paradigm_medium.yaml: change mode to "medium_scale"
```

Then run:
```bash
python -m src.orchestrator.pipeline --stage 1 --identity neutral \
  --paradigm config/paradigm_medium.yaml
```

**Estimates for medium_scale:**
- Cost: ~$110-160
- Time: ~60-90 minutes with default batch_size=10
- Examples: ~11,000 total

### Override with CLI Arguments

You can override paradigm settings:
```bash
# Generate 5000 conversations regardless of paradigm setting
python -m src.orchestrator.pipeline --stage 1 --identity neutral \
  --conversations 5000 --stories 500
```

## Performance Tuning

### Batch Size

Default: `batch_size=10`

**Smaller batch sizes (5-10)**:
- Pro: More conservative, less likely to hit rate limits
- Pro: Easier to track progress
- Con: Slower overall generation

**Larger batch sizes (20-50)**:
- Pro: Much faster generation
- Pro: Better API utilization
- Con: May hit OpenAI rate limits
- Con: More failures if network issues

**Recommendation**: Start with 10, increase to 20-30 if no rate limit issues.

### OpenAI Rate Limits

**gpt-4o-mini** (Stage 1):
- Rate limit: ~500 requests/minute
- Safe batch_size with default: 10-20

**gpt-4** (Stage 2):
- Rate limit: ~200 requests/minute
- Safe batch_size: 10

**If you hit rate limits:**
1. Reduce batch_size to 5
2. Add delays between batches (requires code modification)
3. Upgrade OpenAI tier for higher limits

## Cost Management

### Estimating Costs

**Stage 1** (gpt-4o-mini):
- Conversations: ~$0.008 per conversation
- Stories: ~$0.015 per story

**Stage 2** (gpt-4):
- Lessons: ~$0.02 per lesson

**Total cost formula:**
```
Cost = (conversations * 0.008) + (stories * 0.015) + (lessons * 0.02)
```

### Example Costs

| Scale | Stage 1 | Stage 2 | Total | Time |
|-------|---------|---------|-------|------|
| research_poc | $1.10 | $1.00 | $2.10 | 15 min |
| dev_scale | $9.50 | $6.00 | $15.50 | 1-2 hrs |
| medium_scale | $105 | $100 | $205 | 6-12 hrs |
| large_scale | $950 | $1000 | $1950 | days |

### Cost Reduction Strategies

1. **Use smaller scales for initial testing**
   - Start with research_poc
   - Move to dev_scale to test batch generation
   - Only use medium_scale for serious experiments

2. **Generate data incrementally**
   - Generate Stage 1 data first, train model
   - If results promising, generate Stage 2
   - Avoid regenerating if first attempt works

3. **Use gpt-4o-mini for Stage 2**
   - Modify Stage2Generator to use gpt-4o-mini instead of gpt-4
   - Reduces cost by ~80% but may reduce quality
   - Good for testing, less good for production

## Progress Monitoring

### Real-time Progress

Both generators show:
- Current progress: `Conversations: 450/1000 (445 successful)...`
- Success rate: Number of successful vs attempted generations
- Batch completion: Updates every batch_size examples

### Error Handling

Errors are logged but don't stop generation:
```
⚠ Error in batch: RateLimitError: Rate limit exceeded
  Conversations: 450/1000 (445 successful)...
```

**What to do if you see many errors:**
1. Check OpenAI API key is valid
2. Verify you haven't hit rate limits
3. Reduce batch_size
4. Check internet connectivity

## Next Steps

### After Generating Data

1. **Verify data quality**:
   ```bash
   wc -l data/stage1/nascens/training_data.jsonl
   head -20 data/stage1/nascens/training_data.jsonl
   ```

2. **Train model**:
   ```bash
   python train_stage1_direct.py
   ```

3. **Evaluate results**:
   - Check training loss
   - Test model with sample prompts
   - Compare with baseline

### Scaling to Production

When ready for production scale:

1. **Create production paradigm**:
   ```bash
   cp config/paradigm.yaml config/paradigm_prod.yaml
   # Edit: Set mode to "large_scale" or "production"
   ```

2. **Budget appropriately**:
   - large_scale: ~$2,000-3,000
   - production: ~$10,000-50,000
   - Consider using local LLM for generation instead

3. **Use more powerful hardware**:
   - RTX 3070 GPU (8GB VRAM) for training
   - Larger models (355M or 774M params)
   - More training epochs

4. **Monitor closely**:
   - Watch cost accumulation
   - Check data quality samples regularly
   - Stop if seeing systematic issues

## Troubleshooting

### Batch Generation Not Working

**Problem**: Sequential generation (no speed improvement)

**Solution**: Verify async/await usage:
```bash
# Should see "batch_size: 10 concurrent API calls" in output
# If not, check you're using async pipeline
```

### High Error Rate

**Problem**: Many `⚠ Error in batch` messages

**Possible causes**:
1. **Rate limits**: Reduce batch_size to 5
2. **API key invalid**: Check `echo $OPENAI_API_KEY`
3. **Network issues**: Check internet connection
4. **OpenAI outage**: Check status.openai.com

### Generation Too Slow

**Problem**: Taking much longer than estimated

**Solutions**:
1. Increase batch_size to 20-30
2. Check network speed
3. Verify OpenAI API tier (higher tiers = higher limits)
4. Consider switching to gpt-4o-mini for Stage 2

### Cost Higher Than Expected

**Problem**: Spending more than estimates

**Causes**:
1. Using gpt-4 instead of gpt-4o-mini
2. Generating more examples than paradigm specifies
3. Regenerating due to errors

**Prevention**:
- Always check cost estimates before generating
- Use smaller scales for testing
- Don't regenerate unnecessarily

## Best Practices

1. **Start small, scale up**
   - Begin with research_poc
   - Test with dev_scale
   - Only use medium/large for final runs

2. **Monitor API costs**
   - Check OpenAI usage dashboard regularly
   - Set billing alerts
   - Stop if costs exceed budget

3. **Validate data quality**
   - Sample check 10-20 examples
   - Ensure paradigm settings reflected in data
   - Look for systematic issues early

4. **Iterate efficiently**
   - Don't regenerate entire dataset for small fixes
   - Use smaller paradigm for testing changes
   - Only scale up when confident in approach

5. **Document experiments**
   - Create custom paradigm files for each experiment
   - Name them descriptively (paradigm_experiment_name.yaml)
   - Track which paradigm produced which results

---

**See Also**:
- `PARADIGM_GUIDE.md` - Paradigm configuration system
- `config/paradigm.py` - Paradigm API reference
- `config/paradigm_dev.yaml` - Example dev_scale configuration
