# volume.ps1 - 音量控制
# 用法: powershell -NoProfile -ExecutionPolicy Bypass -File volume.ps1 -Action get
#       powershell ... -Action set -Value 50        (CoreAudio 精确设置，不可用返回 ERR)
#       powershell ... -Action up -Steps 10          (媒体键加大)
#       powershell ... -Action down -Steps 10        (媒体键减小)
#       powershell ... -Action mute
# 说明：CoreAudio 需要系统支持，个别受限环境会失败(ERR)，此时用 up/down/mute 仍然可用。
param(
    [Parameter(Mandatory=$true)][string]$Action,
    [int]$Value = 0,
    [int]$Steps = 10
)
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class VolCtrl {
    // ---- 方式一：媒体键（最兼容）----
    [DllImport("user32.dll")] static extern void keybd_event(byte vk, byte sc, uint fl, UIntPtr x);
    const byte VK_UP = 0xAF, VK_DOWN = 0xAE, VK_MUTE = 0xAD;
    public static void Press(byte vk){ keybd_event(vk,0,0,UIntPtr.Zero); keybd_event(vk,0,2,UIntPtr.Zero); System.Threading.Thread.Sleep(25); }
    public static void Up(int n){ for(int i=0;i<n;i++) Press(VK_UP); }
    public static void Down(int n){ for(int i=0;i<n;i++) Press(VK_DOWN); }
    public static void Mute(){ Press(VK_MUTE); }

    // ---- 方式二：CoreAudio 精确读写 ----
    [ComImport, Guid("BCDE0395-E52F-467C-8E3D-C4579291692E")] class MMDevEnum { }
    [ComImport, Guid("A95664D2-9614-4F35-A746-DE8DB63617E6"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    interface IEnum { int E(int df,int m,out IntPtr d); int G(int df,int r,out IntPtr d); int GetDevice(string id,out IntPtr d); int R(IntPtr c); int U(IntPtr c); }
    [ComImport, Guid("D666063F-1587-4E43-81F1-B948E807363F"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    interface IDev { int Activate(ref Guid i,int c,IntPtr p,out IntPtr o); int Ops(int a,out IntPtr p); int GetId(out IntPtr i); int Gs(out int s); }
    [ComImport, Guid("5CDF2C82-841E-4546-9722-0CF74078229A"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    interface IVol { int R(IntPtr c); int U(IntPtr c); int Gc(out int n); int Sml(float db,ref Guid c); int Smls(float f,ref Guid c); int Gml(out float db); int Gmls(out float f); int Scv(uint i,float db,ref Guid c); int Scvs(uint i,float f,ref Guid c); int Gcv(uint i,out float db); int Gcvs(uint i,out float f); int Sm(bool m,ref Guid c); int Gm(out bool m); }
    [DllImport("ole32.dll")] static extern int CoCreateInstance(ref Guid c,IntPtr o,int ctx,ref Guid i,out IntPtr p);
    static IVol _v;
    static bool _init(){
        if(_v!=null) return true;
        try{
            Guid c=new Guid("BCDE0395-E52F-467C-8E3D-C4579291692E"); Guid i=new Guid("A95664D2-9614-4F35-A746-DE8DB63617E6");
            IntPtr e; if(CoCreateInstance(ref c,IntPtr.Zero,4,ref i,out e)!=0) return false;
            var en=(IEnum)Marshal.GetObjectForIUnknown(e); IntPtr d; if(en.G(0,1,out d)!=0) return false;
            var dv=(IDev)Marshal.GetObjectForIUnknown(d); Guid vi=new Guid("5CDF2C82-841E-4546-9722-0CF74078229A"); IntPtr o;
            if(dv.Activate(ref vi,4,IntPtr.Zero,out o)!=0) return false;
            _v=(IVol)Marshal.GetObjectForIUnknown(o); return true;
        }catch{ return false; }
    }
    public static string Get(){ if(!_init()) return "ERR"; float f; bool m; _v.Gmls(out f); _v.Gm(out m); int p=(int)Math.Round(f*100); return (m?"MUTE|":"OK|")+p; }
    public static string Set(int pct){ if(!_init()) return "ERR"; Guid g=Guid.Empty; float f=Math.Max(0,Math.Min(100,pct))/100f; _v.Smls(f,ref g); return "OK"; }
    public static string MuteSet(bool m){ if(!_init()) return "ERR"; Guid g=Guid.Empty; _v.Sm(m,ref g); return "OK"; }
}
'@

if ($Action -eq 'up') { [VolCtrl]::Up($Steps); Write-Output "OK" }
elseif ($Action -eq 'down') { [VolCtrl]::Down($Steps); Write-Output "OK" }
elseif ($Action -eq 'mute') { $r=[VolCtrl]::MuteSet($true); if($r -eq 'ERR'){ [VolCtrl]::Mute() }; Write-Output "OK" }
elseif ($Action -eq 'unmute') { $r=[VolCtrl]::MuteSet($false); if($r -eq 'ERR'){ [VolCtrl]::Mute() }; Write-Output "OK" }
elseif ($Action -eq 'get') { Write-Output ([VolCtrl]::Get()) }
elseif ($Action -eq 'set') { Write-Output ([VolCtrl]::Set($Value)) }
