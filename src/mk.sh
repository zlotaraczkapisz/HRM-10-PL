cd "$(dirname "$0")"; python3 mkimg.py >/dev/null; sed "s/OLDMEAS/$1/" stub.s > stub_gen.s
python3 -m ziglang cc -target thumb-freestanding-eabihf -mcpu=cortex_m4+vfp4d16sp -Os -nostdlib -fno-builtin -fno-unwind-tables -fno-pic -ffunction-sections -Wall -g -Wl,-e,h_loop -Wl,-T,l.ld -Wl,--no-gc-sections -o m.elf stub_gen.s modes.c || exit 1
python3 -m ziglang objcopy -O binary m.elf m.bin
python3 - <<'P'
from elftools.elf.elffile import ELFFile
e=ELFFile(open('m.elf','rb'));import json
print([(s.name,hex(s['sh_addr']),s['sh_size']) for s in e.iter_sections() if s['sh_flags']&2])
d={s.name:s['st_value'] for s in e.get_section_by_name('.symtab').iter_symbols() if s.name and s['st_info']['type']!='STT_FILE'}
json.dump(d,open('sym.json','w'));print({k:hex(v) for k,v in d.items() if k[:2]=='h_' or k in('key','meas','loop','render')})
P
