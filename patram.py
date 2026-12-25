"""Patram 1.5 adapter. No substitute reader or synthetic predictions in this module."""
import os
from pathlib import Path
from importlib.metadata import version
from checks import DIRECT,AUDIT

MODEL = 'bharatgenai/Patram1.5-7B'

def preflight():
    from huggingface_hub import HfApi, hf_hub_download
    token=os.getenv('HF_TOKEN')
    revision=HfApi(token=token).model_info(MODEL,revision=os.getenv('PATRAM_REVISION','main')).sha
    try:
        sample=hf_hub_download(MODEL,'examples/hf_examples.py',revision=revision,token=token)
    except Exception as exc:
        raise RuntimeError('Check your access on https://huggingface.co/'+MODEL+
            ' and set HF_TOKEN to a read token that can access the gated model.') from exc
    return revision,Path(sample)

class Patram:
    def __init__(self, mode='auto'):
        import torch
        from transformers import AutoProcessor, AutoModelForImageTextToText, BitsAndBytesConfig
        if not torch.cuda.is_available():
            raise RuntimeError('Select a CUDA GPU runtime before loading Patram.')
        rev,example=preflight()
        dev=torch.cuda.get_device_properties(0)
        mem=dev.total_memory/(1024**3)
        bf16=torch.cuda.is_bf16_supported()
        if mode=='auto':
            mode='bf16' if mem>=19 and bf16 else 'nf4'
        if mode=='bf16' and not bf16:
            raise RuntimeError('Choose NF4 or a GPU with BF16 support.')
        if mode not in ('bf16','nf4'):
            raise ValueError(mode)
        self.dtype=torch.bfloat16 if bf16 else torch.float16
        self.meta=dict(model=MODEL,model_revision=rev,precision=mode,compute=str(self.dtype),
                   gpu=dev.name,vram_gib=round(mem,2),torch=str(torch.__version__),
                   transformers=version('transformers'),accelerate=version('accelerate'),
                   pillow=version('pillow'), max_new_tokens=[48,224],do_sample=False)
        kwargs=dict(revision=rev,trust_remote_code=True,token=os.getenv('HF_TOKEN'))
        if mode=='nf4':
            self.meta['bitsandbytes']=version('bitsandbytes')
            kwargs_model=dict(quantization_config=BitsAndBytesConfig(
                load_in_4bit=True,bnb_4bit_quant_type='nf4',bnb_4bit_use_double_quant=True,
                bnb_4bit_compute_dtype=self.dtype,
                llm_int8_skip_modules=['vision_model','vision_tower','visual','lm_head',
                                         'multi_modal_projector','mm_projector']))
        else:
            kwargs_model={}
        print('Patram run settings',self.meta,flush=True)
        self.example=example
        self.proc=AutoProcessor.from_pretrained(MODEL,**kwargs)
        self.model=AutoModelForImageTextToText.from_pretrained(
            MODEL,torch_dtype=self.dtype,device_map={'':0},**kwargs_model,**kwargs).eval()
        self.adapter=None

    def inputs(self,image,prompt):
        p=self.proc
        msg=[{'role':'user','content':[{'type':'image','image':image},{'type':'text','text':prompt}]}]
        # Prefer the multimodal chat template. Some custom processors require separate image input.
        errors=[]
        for variant in ([self.adapter] if self.adapter else ('template','separate','tokenizer')):
            try:
                if variant=='template':
                    inputs=p.apply_chat_template(msg,tokenize=True,add_generation_prompt=True,
                                                  return_dict=True,return_tensors='pt')
                else:
                    renderer=p if variant=='separate' else p.tokenizer
                    prompt_text=renderer.apply_chat_template(msg,tokenize=False,add_generation_prompt=True)
                    inputs=p(text=[prompt_text],images=[image],return_tensors='pt')
                if 'input_ids' not in inputs or not any('pixel' in k or 'image' in k for k in inputs):
                    raise ValueError('No usable text and image inputs')
                self.adapter=variant
                self.meta['input_adapter']=variant
                return inputs
            except (AttributeError,ValueError,TypeError,KeyError,IndexError,RuntimeError) as exc:
                errors.append(f'{variant} {str(exc)[:220]}')
        raise RuntimeError('Check the official processor example at '+str(self.example)+'\n'+'\n'.join(errors))

    def ask(self,image,prompt,budget):
        import torch
        inputs=self.inputs(image,prompt)
        tensors={k:(v.to('cuda:0',dtype=self.dtype) if v.is_floating_point() else v.to('cuda:0'))
                 if torch.is_tensor(v) else v for k,v in inputs.items()}
        with torch.inference_mode():
            ids=self.model.generate(**tensors,max_new_tokens=budget,do_sample=False,num_beams=1)
        ids=getattr(ids,'sequences',ids)
        prompt_ids=tensors['input_ids']
        if torch.equal(ids[:,:prompt_ids.shape[-1]],prompt_ids):
            ids=ids[:,prompt_ids.shape[-1]:]
        decoder=self.proc if hasattr(self.proc,'batch_decode') else self.proc.tokenizer
        return decoder.batch_decode(ids,skip_special_tokens=True)[0].strip()

    def read(self,image):
        return self.ask(image,DIRECT,48),self.ask(image,AUDIT,224)
