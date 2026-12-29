# python3 chk.py <video> name=file ...   -> saves into clips/, 6-frame strips
import sys,subprocess,shutil,os
v=sys.argv[1];U='/mnt/user-data/uploads/L&B/Downloads/'
os.makedirs(f'/mnt/project-files/{v}/clips',exist_ok=True);out=[]
for a in sys.argv[2:]:
    n,f=a.split('=');s=U+f;d=f'/mnt/project-files/{v}/clips/{n}.mp4'
    p=subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height,r_frame_rate:format=duration','-of','csv=p=0',s],capture_output=True,text=True).stdout.split()
    print(n,p)
    subprocess.run(['ffmpeg','-v','error','-y','-i',s,'-vf',f"fps=6/5,scale=640:-1,tile=3x2",'-frames:v','1',f'cf/{n}.jpg']);shutil.copy(s,d);out.append(n)
