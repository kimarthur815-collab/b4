# loads VoxCPM2 without ever having it in memory twice: the weights stay in the file and are looked at from there
import os,json,torch,sys
import torch.nn as nn
from safetensors.torch import load_file
from transformers import LlamaTokenizerFast
import voxcpm.model.voxcpm2 as V2
def load(path):
    keep=[(c,c.reset_parameters) for c in (nn.Linear,nn.Embedding,nn.Conv1d) if hasattr(c,'reset_parameters')]
    config=V2.VoxCPMConfig.model_validate_json(open(path+'/config.json',encoding='utf-8').read()); config.max_length=1400; tok=LlamaTokenizerFast.from_pretrained(path); vae=V2.AudioVAEV2(config=config.audio_vae_config) if getattr(config,'audio_vae_config',None) else V2.AudioVAEV2(); ck=torch.load(path+'/audiovae.pth',map_location='cpu',weights_only=True); vae.load_state_dict(ck.get('state_dict',ck),strict=False); vae=vae.float()
    for c,_ in keep: c.reset_parameters=lambda self:None
    m=V2.VoxCPM2Model(config,tok,vae,None,device='cpu')
    for c,f in keep: c.reset_parameters=f
    sd=load_file(path+'/model.safetensors'); r=m.load_state_dict(sd,strict=False,assign=True); print('missing',[k for k in r.missing_keys if not k.startswith('audio_vae')][:5],'unknown',r.unexpected_keys[:5],flush=True)
    a=m._modules.pop('audio_vae'); m.to(V2.get_dtype(m.config.dtype)); m.audio_vae=a.float(); return m.eval().optimize(disable=True)
