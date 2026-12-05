
"""Offline tests; never downloads actual manga art. Run from game root."""
import importlib.util, tempfile, pathlib, json, io, unittest
from unittest.mock import patch
from PIL import Image
P=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('sources',P/'scripts/sources-art-v44.py')
M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
class Reply:
 def __init__(self,j=None,raw=b'',status=200):
  self.j=j;self.raw=raw;self.status_code=status;self.url='https://example.org/image.png';self.headers={'content-type':'image/png'}
 def json(self):return self.j
 def raise_for_status(self):
  if self.status_code>=400:raise RuntimeError('HTTP '+str(self.status_code))
 def iter_content(self,n):yield self.raw
 def __enter__(self):return self
 def __exit__(self,*args):pass
class Pipeline(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=pathlib.Path(self.t.name)
  self.old=(M.ROOT,M.DATA,M.CACHE)
  M.ROOT=self.root;M.DATA=self.root/'reports';M.DATA.mkdir();M.CACHE=M.DATA/'cache';M.CACHE.mkdir()
  (self.root/'src/v44').mkdir(parents=True)
 def tearDown(self):
  M.ROOT,M.DATA,M.CACHE=self.old;self.t.cleanup()
 def test_all_catalog_groups(self):
  g=M.plan();self.assertEqual(sum(len(x['ids']) for x in g),4788)
  self.assertEqual(len(M.HEROES),3063)
  self.assertTrue(all(len(x['ids'])==1 for x in g if x['kind']=='HERO_SOURCE_CANDIDATE'))
  self.assertEqual(len(M.coverage(g)),4788)
 def test_api_cache_and_form_matching(self):
  g={'group':'g','query':'Goku super saiyan blue','lookup':'Goku','ids':['DB:db-goku-super-saiyan-blue']}
  page={'query':{'pages':[{'title':'Goku','fullurl':'https://example.org/wiki/Goku','images':[{'title':'File:Goku super saiyan blue.png'},{'title':'File:Wiki logo.png'}]}]}}
  files={'query':{'pages':[{'title':'File:Goku super saiyan blue.png','imageinfo':[{'url':'https://example.org/image.png','width':600,'height':800,'descriptionurl':'https://example.org/wiki/File:Goku','extmetadata':{'LicenseShortName':{'value':'Unknown'}}}]}]}}
  with patch('requests.Session.get',side_effect=[Reply(page),Reply(files)]) as get,patch.object(M.time,'sleep'):
   client=M.Client(1)
   out=M.wiki_batch(client,'https://example.org/api.php',[g]);self.assertEqual(len(out['g']),1)
   self.assertEqual(out['g'][0]['ids'],g['ids']);self.assertGreater(out['g'][0]['score'],.9)
   self.assertEqual(M.wiki_batch(client,'https://example.org/api.php',[g]),out)
   self.assertEqual(get.call_count,2)
 def test_stage_and_import(self):
  g={'group':'g','query':'Z Sword','universe':'DB','ids':['DB:db-arme-epee-z'],'names':['Épée Z']}
  c=M.clean_candidate(g,{'title':'Z Sword','url':'https://example.org/image.png','source_page':'https://example.org/wiki/Z_Sword','score':1})
  M.dump(M.DATA/'candidates.json',{'g':[c]})
  buf=io.BytesIO();Image.new('RGB',(480,640),'#604020').save(buf,'PNG');raw=buf.getvalue()
  args=type('Args',(),{'world':'all','limit':20,'previews_per_group':1,'delay':0})()
  with patch('requests.Session.get',return_value=Reply(raw=raw)) as get,patch.object(M.time,'sleep'):
   self.assertEqual(M.stage(args,[g]),1);self.assertEqual(M.stage(args,[g]),1);self.assertEqual(get.call_count,1)
  M.review([g]);self.assertTrue((M.DATA/'REVIEW_IMAGES.html').exists())
  source=self.root/'sample.png';source.write_bytes(raw)
  hero=next(iter(M.HEROES));data=[{'ids':[hero],'local_path':str(source),'identity_verified':True,'permission_verified':True,'rights':'Original test fixture','kind':'editorial_illustration'},{'ids':g['ids'],'local_path':str(source),'identity_verified':True,'permission_verified':True,'rights':'Original test fixture','kind':'editorial_illustration'},{'ids':g['ids'],'local_path':str(source),'identity_verified':False}]
  path=self.root/'approvals.json';M.dump(path,data)
  failed=M.apply(path);self.assertEqual(len(failed),1)
  mapped=M.read(M.DATA/'approved-map.json',{});self.assertEqual(len(mapped),2)
  self.assertEqual(mapped[hero]['path'],mapped[g['ids'][0]]['path']);self.assertTrue((self.root/mapped[hero]['path']).exists())
  self.assertTrue((self.root/'src/v44/approved-art.js').exists())
 def test_refused_host(self):
  with patch('requests.Session.get',return_value=Reply(status=403)) as get,patch.object(M.time,'sleep'):
   cl=M.Client(1)
   with self.assertRaises(RuntimeError):cl.get('https://example.org/api.php')
   with self.assertRaises(RuntimeError):cl.get('https://example.org/api.php',{'q':'other'})
   self.assertEqual(get.call_count,1)
if __name__=='__main__':unittest.main(verbosity=2)
