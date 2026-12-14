"""Production record, including exact shot intervals and source mapping."""
import json,os,sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parent.parent)
def save(p,z):Path(p).write_text(json.dumps(z,indent=2,ensure_ascii=False),encoding='utf-8')
titles=['眼神','灰模','网格','虹膜','睫毛','揭晓','第九版']
spans=[0,36,72,108,144,180,216,288]
purposes=['让观众看清眼神和皮肤','用眨眼切到雕塑造型','让金色网格显示空间结构','放大虹膜的纤维纹理','回到有反光的角膜和睫毛','完整展示面部轮廓','用双眼完成揭晓与署名']
states=['正视镜头','眼睑闭合','灰模转入金色曲面','网格瞳孔占据中心','虹膜纤维填满画面','再次闭眼','回到第九版双眼机位','文字淡出，视线保留']
brief=dict(product_name='BLINK / Portrait IX',core_idea='借一次眨眼揭开拟真皮肤下的三维模型，从虹膜微距拉回完整双眼。',duration_s=12,aspect_ratio='16:9',exact_copy=['Made in Blender.','PORTRAIT   IX'],facts=[dict(value='画面主体是第九版三维眼部模型。',evidence='../Retinol-CG9/Portrait_IX.blend')],assumptions=['X 横向时间线，12 秒，无旁白，英文署名。'],unknowns=['未指定账号、署名和发布时间。'])
assets=[dict(id='portrait',kind='blend',role='identity',source='Portrait IX project',local_path='../Retinol-CG9/Portrait_IX.blend'),dict(id='hero',kind='sequence',role='closing',source='Portrait IX optical renders from 59 to 130',local_path='../Retinol-CG9/optics/cg_0059.png'),dict(id='score',kind='audio',role='score',source='Original score',local_path='audio/mix.wav'),dict(id='fibres',kind='blend',role='macro',source='Sculpted fibre study',local_path='edit/Stroma.blend')]
shots=[];timeline=[];requests=[]
for j,name in enumerate(titles):
 sid='s'+str(j+1)
 shots.append(dict(id=sid,purpose=purposes[j],opening_state=states[j],ending_state=states[j+1]))
 a=spans[j]/24.;b=spans[j+1]/24.
 k=1 if j==6 else 3 if j==3 else 0
 asset=assets[k];ref=asset['id']
 clip='plates/f%03d.png'%spans[j] if j<6 else asset['local_path']
 requests.append(dict(id='r'+sid,media_type='video',shot_ids=[sid],reference_ids=[ref],prompt_file='prompts/direction.md',provider='Local Blender',model='Cycles 4.5.15',mode='3D render' if j!=6 else 'Existing render frames',duration_s=b-a,params={'width':1920,'height':1080,'fps':24,'frame_range':[spans[j],spans[j+1]-1]},candidate_count=1,estimated_total_cost=0,actual_cost=0,status='completed' if 'delivery' in sys.argv else 'planned',bindings={ref:asset['local_path']}))
 timeline.append(dict(request_id='r'+sid,clip_path=clip,at=a,source_in=0.,source_out=b-a,source_duration_s=b-a,source_type='Image sequence, first file',label=name))
requests.append(dict(id='music',media_type='audio',shot_ids=[],purpose='Original 80 BPM instrumental and sound effects',reference_ids=[],prompt_file='prompts/direction.md',provider='Local Python',model='score.py',mode='Original synthesis',duration_s=12,params={'sample_rate':48000,'channels':2},candidate_count=1,estimated_total_cost=0,actual_cost=0,status='completed',bindings={}))
delivery=dict(final_path='delivery/BLINK_X.mp4',edit_project='src/cut.py',limitations=['第一人称宣传文案由发布者自行选择。未登录或上传到 X。','金线是曲面网格可视化，虹膜纤维为独立建模的艺术化特写。'])
for kind in ['technical','audio','visual']:
 p=Path('reviews/'+kind+'.md')
 delivery[kind+'_review']={'status':'passed' if p.is_file() else 'not_reviewed','evidence':str(p) if p.exists() else ''}
save('project.json',dict(schema_version=1,brief=brief,budget=dict(unit='External service fees in USD',cap=0,authorized=True),assets=assets,shots=shots,requests=requests,timeline=timeline,delivery=delivery))
