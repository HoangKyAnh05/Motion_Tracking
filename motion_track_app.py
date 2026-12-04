import os, sys, cv2, math, threading, subprocess, tempfile
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk, ImageDraw

TITLE = 'MotionTrack PC'

class MotionTrackApp:
    def __init__(self, root, source=None):
        self.root=root; root.title(TITLE); root.geometry('1100x760'); root.minsize(850,600)
        self.cap=None; self.path=''; self.frame=None; self.photo=None; self.roi=None; self.drag=None
        self.fps=30; self.total=0; self.pos=0; self.playing=False; self.busy=False; self.scale=1; self.offset=(0,0)
        self.status=tk.StringVar(value='Mở video, chọn thời điểm có người rõ, rồi kéo chuột khoanh người đó.')
        self._ui()
        if source and os.path.isfile(source): self.open_video(source)

    def _ui(self):
        self.root.configure(bg='#17191d')
        bar=tk.Frame(self.root,bg='#22262b',padx=10,pady=8); bar.pack(fill='x')
        for label,cmd in [('Mở video',self.choose),('▶ Phát / Dừng',self.toggle_play),('Chọn lại người',self.clear_roi)]:
            tk.Button(bar,text=label,command=cmd,bg='#343a40',fg='white',relief='flat',padx=12,pady=7).pack(side='left',padx=4)
        tk.Label(bar,text='Khung xuất',fg='white',bg='#22262b').pack(side='left',padx=(22,5))
        self.aspect=ttk.Combobox(bar,state='readonly',width=12,values=['Dọc 9:16','Vuông 1:1','Ngang 16:9']); self.aspect.current(0); self.aspect.pack(side='left')
        tk.Label(bar,text='Zoom',fg='white',bg='#22262b').pack(side='left',padx=(14,4))
        self.zoom=tk.DoubleVar(value=1.7); tk.Scale(bar,from_=1.0,to=3.0,resolution=.1,orient='horizontal',length=130,variable=self.zoom,bg='#22262b',fg='white',highlightthickness=0).pack(side='left')
        tk.Label(bar,text='Mượt',fg='white',bg='#22262b').pack(side='left',padx=(12,4))
        self.smooth=tk.DoubleVar(value=.82); tk.Scale(bar,from_=.2,to=.97,resolution=.01,orient='horizontal',length=120,variable=self.smooth,bg='#22262b',fg='white',highlightthickness=0).pack(side='left')
        tk.Label(bar,text='Giây',fg='white',bg='#22262b').pack(side='left',padx=(12,4))
        self.duration=tk.StringVar(value='10'); tk.Entry(bar,textvariable=self.duration,width=5).pack(side='left')
        tk.Button(bar,text='Xuất clip',command=self.export,bg='#00aeb8',fg='white',relief='flat',padx=16,pady=7).pack(side='right',padx=4)
        self.canvas=tk.Canvas(self.root,bg='#090a0c',highlightthickness=0,cursor='crosshair'); self.canvas.pack(fill='both',expand=True,padx=10,pady=(10,4))
        self.canvas.bind('<ButtonPress-1>',self.down); self.canvas.bind('<B1-Motion>',self.move); self.canvas.bind('<ButtonRelease-1>',self.up); self.canvas.bind('<Configure>',lambda e:self.show_frame())
        bottom=tk.Frame(self.root,bg='#17191d',padx=10,pady=7); bottom.pack(fill='x')
        self.seek=tk.Scale(bottom,from_=0,to=100,orient='horizontal',showvalue=False,command=self.seek_to,bg='#17191d',fg='white',highlightthickness=0); self.seek.pack(fill='x')
        tk.Label(bottom,textvariable=self.status,anchor='w',fg='#d8dce0',bg='#17191d').pack(fill='x')

    def choose(self):
        p=filedialog.askopenfilename(title='Chọn video',filetypes=[('Video','*.mp4 *.mov *.mkv *.avi'),('Tất cả','*.*')])
        if p:self.open_video(p)
    def open_video(self,p):
        if self.cap:self.cap.release()
        c=cv2.VideoCapture(p)
        if not c.isOpened(): messagebox.showerror(TITLE,'Không mở được video.'); return
        self.cap=c; self.path=p; self.fps=c.get(cv2.CAP_PROP_FPS) or 30; self.total=int(c.get(cv2.CAP_PROP_FRAME_COUNT)); self.pos=0; self.roi=None
        self.seek.configure(to=max(1,self.total-1)); self.read_frame(0)
        self.status.set(f'{os.path.basename(p)}  |  {self.total/max(1,self.fps):.1f}s — kéo khoanh quanh học viên cần bám.')
    def read_frame(self,n):
        if not self.cap:return
        self.cap.set(cv2.CAP_PROP_POS_FRAMES,int(n)); ok,fr=self.cap.read()
        if ok:self.frame=fr; self.pos=int(n); self.show_frame()
    def seek_to(self,val):
        if self.cap and not self.busy and not self.playing:
            n=int(float(val))
            if abs(n-self.pos)>1:self.read_frame(n)
    def toggle_play(self):
        if not self.cap:return
        self.playing=not self.playing
        if self.playing:self._tick()
    def _tick(self):
        if not self.playing or not self.cap:return
        n=min(self.total-1,self.pos+max(1,round(self.fps/12)))
        if n>=self.total-1:self.playing=False;return
        self.read_frame(n); self.seek.set(n); self.root.after(40,self._tick)
    def show_frame(self):
        if self.frame is None:return
        h,w=self.frame.shape[:2]; cw=self.canvas.winfo_width(); ch=self.canvas.winfo_height()
        if cw<=1 or ch<=1:
            self.root.after(120,self.show_frame); return
        s=min(cw/w,ch/h); self.scale=s
        rw,rh=int(w*s),int(h*s); self.offset=((cw-rw)//2,(ch-rh)//2)
        rgb=cv2.cvtColor(self.frame,cv2.COLOR_BGR2RGB); im=Image.fromarray(rgb).resize((rw,rh)); self.photo=ImageTk.PhotoImage(im)
        self.canvas.delete('all'); ox,oy=self.offset; self.canvas.create_image(ox,oy,image=self.photo,anchor='nw')
        if self.roi:
            x,y,bw,bh=self.roi; self.canvas.create_rectangle(ox+x*s,oy+y*s,ox+(x+bw)*s,oy+(y+bh)*s,outline='#00f0c8',width=3)
            self.canvas.create_text(ox+x*s,oy+y*s-8,text='Đối tượng',fill='#00f0c8',anchor='sw')
    def down(self,e): self.drag=(e.x,e.y); self.roi=None
    def move(self,e):
        if self.drag:
            self.show_frame(); self.canvas.create_rectangle(*self.drag,e.x,e.y,outline='#00f0c8',width=3)
    def up(self,e):
        if not self.drag or self.frame is None:return
        x0,y0=self.drag; self.drag=None; ox,oy=self.offset; s=self.scale; h,w=self.frame.shape[:2]
        x1=max(0,min(w-1,int((min(x0,e.x)-ox)/s))); y1=max(0,min(h-1,int((min(y0,e.y)-oy)/s)))
        x2=max(0,min(w,int((max(x0,e.x)-ox)/s))); y2=max(0,min(h,int((max(y0,e.y)-oy)/s)))
        if x2-x1>=8 and y2-y1>=8:
            self.roi=(x1,y1,x2-x1,y2-y1); self.show_frame(); self.status.set('Đã chọn người. Xuất clip để tracking và tạo khung hình bám theo.')
    def clear_roi(self): self.roi=None; self.show_frame(); self.status.set('Kéo chuột khoanh quanh học viên cần bám.')
    def output_size(self,fw,fh):
        a=self.aspect.get()
        ratio={'Dọc 9:16':9/16,'Vuông 1:1':1,'Ngang 16:9':16/9}[a]
        if fw/fh >= ratio:
            baseh=fh; basew=min(fw,int(fh*ratio))
        else:
            basew=fw; baseh=min(fh,int(fw/ratio))
        return max(2,basew//2*2),max(2,baseh//2*2)
    def export(self):
        if not self.path or not self.roi: messagebox.showinfo(TITLE,'Mở video rồi kéo khoanh chọn một người trước khi xuất.');return
        try: secs=max(.5,min(float(self.duration.get()),600))
        except ValueError: messagebox.showerror(TITLE,'Thời lượng cần là số giây.');return
        p=filedialog.asksaveasfilename(title='Lưu video tracking',defaultextension='.mp4',initialfile='tracking.mp4',filetypes=[('MP4','*.mp4')])
        if not p:return
        start=self.pos; roi=self.roi; self.busy=True; self.status.set('Đang tracking và xuất video…')
        threading.Thread(target=self._render,args=(p,start,roi,secs),daemon=True).start()
        self.root.after(400,self._poll)
    def _poll(self):
        if self.worker_done:
            self.busy=False; self.status.set(self.worker_done); self.worker_done='';return
        self.root.after(400,self._poll)
    def _render(self,out,start,roi,secs):
        proc=None; temp=None
        try:
            cap=cv2.VideoCapture(self.path); fps=cap.get(cv2.CAP_PROP_FPS) or 30; fw=int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); fh=int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            ow,oh=self.output_size(fw,fh); nframes=min(int(secs*fps),max(1,self.total-start))
            x,y,bw,bh=roi; tracker=cv2.TrackerMIL_create(); cap.set(cv2.CAP_PROP_POS_FRAMES,start); ok,first=cap.read()
            if not ok:raise RuntimeError('Không đọc được khung hình đã chọn.')
            tracker.init(first,tuple(int(v) for v in roi)); smooth=self.smooth.get(); cx=x+bw/2; cy=y+bh/2; alpha=1-smooth
            try:
                import imageio_ffmpeg
                ff=imageio_ffmpeg.get_ffmpeg_exe()
            except Exception: ff='ffmpeg'
            temp=out+'.silent.mp4'
            cmd=[ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{ow}x{oh}','-r',str(fps),'-i','-','-an','-c:v','libx264','-preset','ultrafast','-crf','19',temp]
            proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
            frame=first
            for i in range(nframes):
                if i:
                    ok,frame=cap.read()
                    if not ok:break
                    good,box=tracker.update(frame)
                    if good:
                        tx,ty,tw,th=box; txc=tx+tw/2; tyc=ty+th/2; cx+=max(-fw*.035,min(fw*.035,(txc-cx)*alpha)); cy+=max(-fh*.035,min(fh*.035,(tyc-cy)*alpha))
                # crop follows selected subject; crop dimensions set by requested aspect/zoom
                cropw=min(fw,max(2,int(ow/self.zoom.get()))); croph=min(fh,max(2,int(oh/self.zoom.get())))
                if cropw/croph > ow/oh:cropw=int(croph*ow/oh)
                else:croph=int(cropw*oh/ow)
                left=max(0,min(fw-cropw,int(cx-cropw/2))); top=max(0,min(fh-croph,int(cy-croph/2)))
                crop=frame[top:top+croph,left:left+cropw]
                proc.stdin.write(cv2.resize(crop,(ow,oh),interpolation=cv2.INTER_AREA).tobytes())
            proc.stdin.close(); err=proc.stderr.read().decode('utf-8','replace'); code=proc.wait(); cap.release()
            if code:raise RuntimeError(err[-500:] or 'FFmpeg xuất video lỗi.')
            # Restore original audio from the same start position, when the source has audio.
            mux=[ff,'-y','-loglevel','error','-i',temp,'-ss',f'{start/fps:.4f}','-i',self.path,'-map','0:v:0','-map','1:a:0?','-c:v','copy','-c:a','aac','-shortest',out]
            m=subprocess.run(mux,capture_output=True,text=True)
            if m.returncode:os.replace(temp,out)
            else:os.remove(temp)
            self.worker_done='Xuất xong: '+out
        except Exception as e:
            if proc and proc.poll() is None:proc.kill()
            self.worker_done='Lỗi xuất video: '+str(e)
        finally:
            if temp and os.path.exists(temp):
                try:os.remove(temp)
                except:pass

def main():
    root=tk.Tk(); src=sys.argv[1] if len(sys.argv)>1 else None; app=MotionTrackApp(root,src); app.worker_done=''; root.mainloop()
if __name__=='__main__':main()
