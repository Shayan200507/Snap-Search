from transformers import CLIPModel,CLIPProcessor
from PIL import Image
import torch
from pathlib import Path
class ModelService:

    def __init__(self, model: CLIPModel,processor: CLIPProcessor,device: str):
            self.model = model
            self.processor = processor
            self.device = device

    def generate_embedding(self, file_path: str):
        with Image.open(Path(file_path)) as image:
            inputs = self.processor(
                images=image.convert("RGB"),
                return_tensors="pt"
            ).to(self.device)

        with torch.no_grad():
            output = self.model.get_image_features(
            pixel_values=inputs["pixel_values"]
            )

            if isinstance(output, torch.Tensor):
                image_embedding = output
            else:
                image_embedding = output.pooler_output

            image_embedding = torch.nn.functional.normalize(image_embedding, dim=-1)

            return image_embedding



    def generate_text_embedding(self,query:str):
        inputs = self.processor(
            text=query,
            return_tensors="pt",
            truncation=True
        ).to(self.device)

        with torch.no_grad():
            output = self.model.get_text_features(
            input_ids=inputs["input_ids"],
            attention_mask=inputs["attention_mask"]
        )

        if isinstance(output, torch.Tensor):
            text_embedding = output
        else:
            text_embedding = output.pooler_output

        text_embedding = torch.nn.functional.normalize(
            text_embedding, dim=-1
        )

        return text_embedding

                 
                  
