/* RatNES NTSC movie host. Frame and event precedence follow src/run.rt. */
#[path="wav.rs"] mod wav;
use std::{env,fs,io::{Write,BufWriter}};
use nes::{Nes,Input,Output,PowerOn};
fn main(){
    let arg:Vec<_>=env::args().collect();
    assert!(arg.len()>=4,"ratnes_capture.exe ROM MOVIE OUTPUT_PREFIX [MAX_FRAMES] [LATCH_FILE]");
    let movie=movie::rnm::parse(&fs::read(&arg[2]).unwrap()).unwrap();
    let image=fs::read(&arg[1]).unwrap();
    let rom=cart::parse(&image).unwrap();
    let mut machine=Nes::power_on(rom,PowerOn::default()).unwrap();
    let mut out=Output::new();
    out.want_audio=true;
    let mut mix=wav::Resampler::new(236250000,11,12);
    mix.samples.reserve(movie.frames.len()*802);
    let mut video=BufWriter::new(fs::File::create(format!("{}.idx",arg[3])).unwrap());
    let mut pads=Vec::with_capacity((movie.events.len()+movie.frames.len())*2);
    let mut log=BufWriter::new(fs::File::create(format!("{}.log",arg[3])).unwrap());
    let mut cycle=0u64;
    let mut apu=BufWriter::new(fs::File::create(format!("{}.apu",arg[3])).unwrap());
    let mut activity=[0u64;5];
    let mut e=0;
    let limit=arg.get(4).and_then(|s|s.parse::<usize>().ok()).unwrap_or(movie.frames.len());
    let fixed=arg.get(5).map(|s|fs::read(s).unwrap());
    let mut nearest=u64::MAX;
    let mut last=0;
    let mut pixels=[0u8;61440];
    for (i,f) in movie.frames.iter().take(limit).enumerate(){
        assert!(!f.power && !f.reset);
        let mut input=Input{pads:f.pads,reset:false};
        let frame=machine.frames();
        while machine.frames()==frame {
            if e<movie.events.len() && movie.events[e].cycle==cycle {
                let ev=movie.events[e];assert!(!ev.power && !ev.reset);input.pads=ev.pads;e+=1;
            }
            if let Some(ref bytes)=fixed {
                let p=pads.len();
                input.pads=if p+1<bytes.len(){[bytes[p],bytes[p+1]]}else{[0,0]};
            }
            let high=machine.ports.out_strobe;
            if (104795244..494475294).contains(&cycle) {
                let bus=machine.cpu.pins();
                if bus.write && (0x4000..=0x4015).contains(&bus.addr) && bus.addr!=0x400d {
                    apu.write_all(&[bus.addr as u8,bus.data]).unwrap();
                }
            }
            machine.cycle(input,&mut out);
            cycle+=1;
            if high && !machine.ports.out_strobe {
                nearest=nearest.min(cycle-last);last=cycle;
                pads.extend_from_slice(&machine.ports.shift);
            }
        }
        for l in out.audio.drain(..){
            if (3550..16568).contains(&i){
                for (k,a) in [l.pulse1,l.pulse2,l.triangle,l.noise,l.dmc].iter().enumerate(){
                    activity[k]+=(*a>0) as u64;
                }
            }
            mix.push(l.pulse1,l.pulse2,l.triangle,l.noise,l.dmc,0);}
        for (dest,&p) in pixels.iter_mut().zip(&out.video.pixels){*dest=(p&63) as u8;}
        video.write_all(&pixels).unwrap();
        writeln!(log,"{} {} {} {} {:04x}",i,cycle,e,pads.len()/2,machine.cpu.pc).unwrap();
        if i%1000==0 {println!("frame {i} cycle {cycle} events {e} PC {:04x}", machine.cpu.pc);}
    }
    println!("{} frames, {cycle} cycles, {e} events, {} latches, minimum gap {nearest} cycles",machine.frames(),pads.len()/2);
    println!("Nonzero channel cycles {:?}",activity);
    if let Some(bytes)=fixed{
        assert!(pads.starts_with(&bytes) && pads[bytes.len()..].iter().all(|&x|x==0));
    }
    fs::write(format!("{}.pads",arg[3]),pads).unwrap();
    fs::write(format!("{}.wav",arg[3]),wav::encode_wav(&mix.samples)).unwrap();
}

