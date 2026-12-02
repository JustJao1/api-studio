"""Loopback-only HTTP workspace. Maintainer: João Victor da Silva (JustJao1)."""
import argparse,base64,csv,datetime as dt,io,json,mimetypes,os,re,threading,time,urllib.parse,urllib.request
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from engine import *
ROOT=Path(__file__).resolve().parent

class Workspace:
    def __init__(self,path,port):self.store=Store(path);self.store.seed();self.port=port;self.stop=threading.Event();self.monitor_lock=threading.Lock();self.flow_lock=threading.Lock()
    def state(self,p):
        kinds=["requests","runs"]
        data={k:self.store.list(p,k) for k in kinds};
        return data
    def action(self,p,a,d):
        s=self.store;d=obj(d)
        if p=='api':
            if a in ('save','send'):
                q={'name':text(d.get('name') or 'Requisição',120),'method':text(d.get('method'),10),'url':text(d.get('url'),2000),'headers':obj(d.get('headers',{})),'body':str(d.get('body','')),'variables':obj(d.get('variables',{})),'assertions':array(d.get('assertions',[]))}
                need(len(q['assertions'])<=50,'Limite de 50 testes.');need(q['method'] in ('GET','POST','PUT','PATCH','DELETE','HEAD','OPTIONS'),'Método inválido.')
                if a=='save':
                    need(not any(k.lower() in ('authorization','x-api-key','api-key','cookie') for k in q['headers']),'Não salve credenciais em coleções.');
                    if d.get('id'):prior=s.get(p,'requests',d['id']);q.update(id=prior['id'],created=prior['created'])
                    return s.put(p,'requests',q)
                return self.send(q)
            if a=='suite':return [self.send(q) for q in reversed(s.list(p,'requests'))]
            if a=='delete':s.remove(p,'requests',d['id']);return {'ok':True}
        raise ValueError('Operação desconhecida.')
    def send(self,q):
        r=http_call(substitute(q['url'],q['variables']),q['method'],{k:substitute(v,q['variables']) for k,v in q['headers'].items()},substitute(q['body'],q['variables']),self.port);r['tests']=check_assertions(r,q['assertions']);record=self.store.put('api','runs',{'name':q['name'],'method':q['method'],'status':r['status'],'ms':r['ms'],'passed':sum(t['pass'] for t in r['tests']),'total':len(r['tests'])});self.store.trim('api','runs',300);return {**r,'name':q['name'],'run_id':record['id']}

