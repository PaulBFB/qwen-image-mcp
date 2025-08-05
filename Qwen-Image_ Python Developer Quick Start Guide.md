# Qwen-Image: Python Developer Quick Start Guide

## Overview

**Qwen-Image** is a powerful image generation foundation model that excels at **complex text rendering** and **precise image editing**. It supports both English and Chinese text rendering with exceptional quality and offers comprehensive image generation and editing capabilities.[^1]

## Installation

First, install the required dependencies:

```bash
pip install git+https://github.com/huggingface/diffusers
pip install torch
```


## Basic Usage

### 1. Import Required Libraries

```python
from diffusers import DiffusionPipeline
import torch
```


### 2. Initialize the Model

```python
model_name = "Qwen/Qwen-Image"

# Determine device and data type
if torch.cuda.is_available():
    torch_dtype = torch.bfloat16
    device = "cuda"
else:
    torch_dtype = torch.float32
    device = "cpu"

# Load the pipeline
pipe = DiffusionPipeline.from_pretrained(model_name, torch_dtype=torch_dtype)
pipe = pipe.to(device)
```


### 3. Define Quality Enhancement Prompts

```python
positive_magic = {
    "en": "Ultra HD, 4K, cinematic composition.",  # for English prompts
    "zh": "超清，4K，电影级构图"  # for Chinese prompts
}
```


## Image Generation

### Basic Generation

```python
# Define your prompt
prompt = "A serene mountain landscape with a crystal clear lake"
negative_prompt = ""  # Optional: describe what you don't want

# Generate image
image = pipe(
    prompt=prompt + positive_magic["en"],
    negative_prompt=negative_prompt,
    width=1664,
    height=928,
    num_inference_steps=50,
    true_cfg_scale=4.0,
    generator=torch.Generator(device=device).manual_seed(42)
).images[^0]

# Save the image
image.save("generated_image.png")
```


### Aspect Ratio Control

```python
# Predefined aspect ratios
aspect_ratios = {
    "1:1": (1328, 1328),    # Square
    "16:9": (1664, 928),    # Widescreen
    "9:16": (928, 1664),    # Portrait/Mobile
    "4:3": (1472, 1140),    # Standard
    "3:4": (1140, 1472)     # Portrait standard
}

# Select aspect ratio
width, height = aspect_ratios["16:9"]

image = pipe(
    prompt=prompt + positive_magic["en"],
    width=width,
    height=height,
    # ... other parameters
).images[^0]
```


## Advanced Text Rendering

Qwen-Image excels at rendering text within images. Here's an example:[^1]

```python
text_prompt = '''A coffee shop entrance features a chalkboard sign reading "Qwen Coffee 😊 $2 per cup," with a neon light beside it displaying "通义千问". Next to it hangs a poster showing a beautiful Chinese woman, and beneath the poster is written "π≈3.1415926-53589793-23846264-33832795-02384197".'''

image = pipe(
    prompt=text_prompt + positive_magic["en"],
    negative_prompt="",
    width=1664,
    height=928,
    num_inference_steps=50,
    true_cfg_scale=4.0,
    generator=torch.Generator(device=device).manual_seed(42)
).images[^0]

image.save("text_rendering_example.png")
```


## Key Parameters

| Parameter | Description | Recommended Values |
| :-- | :-- | :-- |
| `num_inference_steps` | Number of denoising steps | 20-50 (higher = better quality, slower) |
| `true_cfg_scale` | Classifier-free guidance scale | 3.0-7.0 (higher = more prompt adherence) |
| `generator` | Random seed for reproducibility | `torch.Generator(device).manual_seed(seed)` |
| `width`, `height` | Image dimensions | Use predefined aspect ratios |

## Best Practices

1. **Memory Management**: Use `torch.bfloat16` on GPU for better memory efficiency[^1]
2. **Quality Enhancement**: Always append quality prompts (`positive_magic`) for better results[^1]
3. **Reproducibility**: Use fixed seeds for consistent outputs
4. **Text Rendering**: Qwen-Image excels at both English and Chinese text - leverage this capability[^1]
5. **Aspect Ratios**: Use the predefined ratios for optimal results

## Capabilities

Qwen-Image supports various tasks including:[^1]

- **Image Generation**: Photorealistic to artistic styles
- **Text Rendering**: High-fidelity text in multiple languages
- **Image Editing**: Style transfer, object manipulation
- **Image Understanding**: Object detection, segmentation, depth estimation


## License

Qwen-Image is licensed under Apache 2.0, making it free for both commercial and non-commercial use.[^1]

## Troubleshooting

- **CUDA Out of Memory**: Reduce image dimensions or use `torch.float32`
- **Slow Generation**: Reduce `num_inference_steps` or use GPU
- **Poor Text Quality**: Ensure you're using the quality enhancement prompts

For more advanced usage and examples, refer to the official [Hugging Face model page](https://huggingface.co/Qwen/Qwen-Image).
