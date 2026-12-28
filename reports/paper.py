"""Run with system Python, ReportLab, selected run folders and TNR_DIR pointing at Times*.TTF."""
import os,re,csv,json
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
for key,suffix in [('T',''),('B','bd'),('I','i')]:
    fm.registerFont(TTFont(key,str(Path(os.environ.get('TNR_DIR','build/paper'))/('Times'+suffix+'.TTF'))))
runs=[Path(json.load(open('results/processed/'+n+'.json'))['run']) for n in ['raweco_20261228T001525Z','baseline_ppa']]
c=Canvas('reports/NEXUS-FP4.pdf',pagesize=(612,792),initialFontName='T',initialFontSize=10)
c.setTitle('NEXUS-FP4 | Exact Block-Scaled Arithmetic on SKY130')
c.setAuthor('NEXUS-FP4 Project')
W=250
def label(x,y,t,f='T',s=10,a='left'):
    c.setFont(f,s)
    {'center':c.drawCentredString,'left':c.drawString,'right':c.drawRightString}[a](x,y,t)
def line(x,y,w):
    c.setLineWidth(.55);c.line(x,y,x+w,y)
def col(n,h=739):
    global x,y
    x=46+270*n;y=h
def end():
    print(c.getPageNumber(),x,round(y))
    assert y>34
def page():
    end();label(306,24,str(c.getPageNumber()),'T',9,'center');c.showPage();col(0)
def right(h=739):
    end();col(1,h)
def p(t,f='T',s=10):
    global y
    lines=simpleSplit(t,f,s,W)
    for i,l in enumerate(lines):
        obj=c.beginText(x,y);obj.setFont(f,s)
        if i<len(lines)-1 and l.count(' '):
            obj.setWordSpace((W-fm.stringWidth(l,f,s))/l.count(' '))
        obj.textOut(l);obj.setWordSpace(0);c.drawText(obj);y-=s*1.23
    y-=5
def h(t):
    global y
    y-=5; label(x+W/2,y,t,'B',10,'center');y-=17
def sub(t):
    global y
    y-=3;label(x,y,t,'I',10.5);y-=15
def eq(t):
    global y
    label(x+125,y,t,'I',11,'center');y-=19
def table(num,title,rows,widths,step=13):
    global y
    label(x+125,y-4,'TABLE '+num,'T',9,'center')
    label(x+125,y-16,title.upper(),'T',8.5,'center');y-=22;line(x,y,W)
    for i,r in enumerate(rows):
        pos=x
        for j,(cell,w) in enumerate(zip(r,widths)):
            f='B' if not i else 'T'
            assert fm.stringWidth(cell,f,9)<w-2,cell
            label(pos+2 if not j else pos+w-2,y-step+3,cell,f,9,'left' if not j else 'right')
            pos+=w
        y-=step
        if not i:line(x,y,W)
    line(x,y-1,W);y-=17
def layout(idx,height=191):
    global y
    data=next((runs[idx]/'final/def').glob('*.def')).read_text()
    a,b=map(int,re.search(r'DIEAREA .*?\( (\d+) (\d+) \) ;',data).groups())
    scale=height/b
    c.saveState();c.translate(x+(W-a*scale)/2,y-height);c.scale(scale,scale)
    c.setLineWidth(900);c.rect(0,0,a,b)
    for metal,width in [(2,240),(3,500)]:
        path=c.beginPath();count=0
        for u,v,r,t in re.findall(r'(?:ROUTED|NEW) met'+str(metal)+r' \( (\d+) (\d+) \) \( ([*\d]+) ([*\d]+) \)',data):
            if metal==2 and abs(int(v)-int(v if t=='*' else t))<12000: continue
            path.moveTo(int(u),int(v));path.lineTo(int(u if r=='*' else r),int(v if t=='*' else t));count+=1
        c.setLineWidth(width);c.drawPath(path);print('segments',metal,count)
    c.restoreState();y-=height+12
    p('Fig. '+str(idx+2)+'. '+['Raw array, 337.035 × 347.755 µm.','Scaled array, 507.825 × 518.545 µm.'][idx]+' Final DEF signal routes on metal 3 and vertical metal 2 runs of at least 12 µm. Line widths exaggerated.','T',8.5)
def diagram():
    global y
    for i,t in enumerate(['Four row inputs and four column inputs','16 parallel signed E2M1 multiply–accumulators','16 stored 13-bit block dots','Shared E4M3 scale product and shift','16 signed 56-bit sums, serial readout']):
        c.rect(x+9,y-18,232,18);label(x+125,y-12,t,'T',9.3,'center')
        if i<4:
            c.line(x+125,y-18,x+125,y-28)
            for dx in [-3,3]:c.line(x+125,y-28,x+125+dx,y-24)
        y-=28
    y-=2;p('Fig. 1. Scaled datapath. Scale bytes enter the shared unit from registers loaded on the first beat of each block.','T',8.5)
col(0,646)
label(306,733,'NEXUS-FP4: Exact Block-Scaled E2M1','T',22,'center')
label(306,707,'Multiply–Accumulate Arrays on SKY130','T',22,'center')
label(306,677,'NEXUS-FP4 Project  •  Physical Design and Verification Study','I',11,'center')
p('Abstract—This paper evaluates two 4 × 4 low-precision arithmetic macros through routed layout. Both compute exact integer products of E2M1 operands. The second adds a shared block scaler and a 56-bit accumulator per output. At 25 MHz, the raw macro sustains 400 million multiply–accumulates per second. The scaled macro sustains 130.61 million for a single 16-term tile, including start and drain. Extracted activity-based estimates are 1.502 and 3.264 mW, respectively. Both layouts pass nine timing corners, two layout rule checks and netlist comparison. The comparison exposes the cost of the complete scaled interface and its schedule.','B',9.5)
p('Index Terms—FP4, NVFP4, fixed-point arithmetic, hardware verification, SKY130, physical design.','I',9.5)
h('I. INTRODUCTION')
p('A four-bit operand does not imply a four-bit reduction. Different blocks can use very different scale factors. Adding unscaled partial sums before applying those factors would change the dot product. The central design question is how to preserve the represented values while bounding hardware width and service time.')
p('The work follows the published E2M1 payload and two-level scaling convention [1]–[3]. It defines a local arithmetic contract so that the reference, RTL and gate simulations can be compared without depending on a vendor accumulation order. The resulting macro is an independent implementation.')
sub('A. Experimental boundary')
p('The raw design exposes sixteen signed block dots in parallel. The scaled design accepts scale metadata, sequences multiple blocks and returns one output per transfer. Both target the same standard-cell library, synthesis strategy and clock. Their different interfaces make the pair useful for studying whole-macro costs.')
sub('B. Contribution and evaluation')
p('The study links three levels of evidence. An integer bound establishes the required widths. Cycle-accurate tests check when each result appears. Routed netlists and parasitic extraction establish the physical cost at a fixed operating point. The final database identifiers and gate activity are preserved with the project [4].')
p('The principal tradeoff is whether a shared scale unit can reduce duplication while retaining useful throughput. To make that tradeoff visible, the evaluation counts all service cycles and reports the raw and scaled boundaries separately.')
right(646)
h('II. EXACT ARITHMETIC')
p('For a payload d, define q = 2d. The high bit supplies the sign. Both zero encodings map to integer zero. The remaining three bits select a magnitude, including the finite maximum and the subnormal half-unit.')
table('I','E2M1 magnitude decoding',[['Bits','000','001','010','011','100','101','110','111'],['|d|','0','0.5','1','1.5','2','3','4','6'],['|q|','0','1','2','3','4','6','8','12']],[34]+[27]*8)
p('Five signed bits cover q from −12 to +12. Multiplication gives p = qA × qB in [−144, 144]. Nine signed bits suffice. Sixteen products can reach ±2304, so a 13-bit accumulator stores the raw sum P. The represented block dot before scaling is P/4.')
sub('A. Scale alignment and width proof')
p('For each positive or zero E4M3 scale S, let u = 512S. For exponent e and fraction f, u equals f at e = 0 and (8 + f) times two raised to e − 1 otherwise. The maximum is 229,376. The host rejects sign-one bytes and the reserved payload 127.')
eq('R = Σ P(b) × uA(b) × uB(b)                         (1)')
p('Each term has magnitude at most 2304 × 229376² = 121,221,156,962,304. With 256 blocks the bound is 31,032,616,182,349,824. This is below the positive limit of signed 56-bit storage. The reduction therefore needs no intermediate rounding for legal inputs.')
sub('B. Worked example')
p('For sixteen pairs of +6 and −6, P = −2304. With scales 0.5 and 2, the scale codes decode to integers 256 and 1024. The exact result is −603,979,776. Dividing by 1,048,576 yields −576, equal to sixteen products of −36. The host also applies the two tensor factors and rounds once to binary32.')
sub('C. Why alignment must precede accumulation')
p('Consider two blocks with raw sums +4 and −4. If the products of their scale factors are 2 and 1, respectively, the true result before tensor scaling is (+4 × 2 − 4 × 1)/4 = 1. Combining the raw sums first gives zero, which no later multiplier can correct. Equation (1) preserves the individual block weights exactly.')
p('A zero scale also nulls the entire contribution. The host zero-pads incomplete groups so each accepted transaction contains a whole number of blocks.')
page()
h('III. MICROARCHITECTURE')
diagram()
sub('A. Output-stationary computation')
p('Each processing element owns one row–column pair. On a transfer, each A nibble fans across its row and each B nibble down its column. Sixteen products are computed from eight incoming nibbles. The first accepted beat replaces the previous partial sum. A gap in valid data leaves both the beat index and the accumulated value unchanged.')
p('The controller captures the row and column scale bytes on the first beat. After beat sixteen it freezes the raw results and lowers input ready. One shared datapath selects a signed dot, multiplies the two reconstructed mantissas and shifts by their combined exponent. Each cycle updates one wide sum in row-major order.')
sub('B. Cycle model')
p('Let L = M × N be the number of outputs and B = K/16 the block count. One start cycle precedes B groups of sixteen load and L scale cycles. Draining the last tile takes another L cycles with no backpressure.')
eq('Cycles = 1 + B(16 + L) + L                         (2)')
table('II','No-stall service time for a 4 × 4 tile',[['K','Blocks','MACs','Cycles','MACs/cycle'],['16','1','256','49','5.224'],['32','2','512','81','6.321'],['4096','256','65,536','8,209','7.983']],[46,40,49,48,67])
p('The active compute rate is 16 MACs per cycle. The long-reduction average approaches eight because scaling occupies half the block service interval. During output stalls, valid, index and data must remain stable until the receiver accepts the word.')
right()
h('IV. VERIFICATION STRATEGY')
p('The Python model separates payload quantization, scale conversion and exact integer reduction. Host quantization uses nearest-even selection with finite clipping. Each 16-element group receives a nonnegative E4M3 factor. Tensor normalization uses the maximum input magnitude divided by 2688, with explicit zero and tiny-scale handling.')
p('Cocotb drives the synchronous RTL under Icarus. Directed cases include identity, cancellation, signed extrema, zeros, reset, clear, input gaps and output stalls. Random tests use fixed seeds. A separate sweep compares the registered scaled output to the integer reference for every permitted ordered pair of block scales.')
table('III','Verification evidence through Phase 4',[['Check','Coverage','Outcome'],['Counter smoke test','262 checks','Pass'],['Python reference','530 tests','Pass'],['Decoder / multiplier','16 / 256','Pass'],['MAC control and data','1,343 edges','Pass'],['Array dimensions','9 shapes','Pass'],['Legal block scale pairs','16,129','Pass'],['Padded scale sweep','16,384 words','Pass'],['Host round trip','96 results','Pass'],['Raw gate replay','4,096 values','Pass'],['Scaled gate replay','128 words','Pass']],[122,81,47],14)
sub('A. Coverage interpretation')
p('The array uses M and N independently selected from 1, 2 and 4. Each shape runs fourteen transactions including K = 4096. The scale sweep packs four rows and four columns at a time, repeating edge values for padding. Alternating rows exercise both signs, with one sign per ordinary scale pair.')
p('Six additional 4 × 32 by 32 × 4 transactions compare the host reconstruction against exact rational sums of dequantized elements. This checks scale application and final rounding. It does not measure model accuracy on an application dataset.')
sub('B. Structural checks')
p('Verilator lint and Yosys structural checks passed. Generic synthesis produced 315 cells for the standalone MAC and 7,981 for the flattened scaled top. Two SAT checks prove selected zero-product identities. Full sequential equivalence remains outside this verification scope.')
page()
h('V. PHYSICAL IMPLEMENTATION')
p('OpenLane 2.3.10 orchestrated synthesis, floorplanning, power distribution, placement, clock-tree synthesis, routing and extraction using SKY130A high-density cells. Both runs used the AREA 0 synthesis strategy, a requested 35% core utilization and a 45% placement density target. The floorplans were sized independently.')
p('The 40 ns clock has 0.25 ns uncertainty and a 0.15 ns transition assumption. Maximum input and output delays are 8 ns. Minimum input and output delays are +0.5 and −0.1 ns. The same constraints were retained through the repair experiments.')
layout(0)
layout(1)
right()
h('VI. CLOSURE AND REPAIR')
p('The initial scaled layout passed setup and hold while still failing electrical rules. At the worst slow corner, 436 slew and 14 capacitance checks failed. Three antenna nets remained after routing. This distinction matters because positive path slack alone cannot establish physical closure.')
p('The first repair supplied an incorrectly quoted corner list. Log inspection showed the resizer had read the typical library. The run was retained as a failed attempt. Explicit slow-library selection and tighter margins reduced the electrical counts to one each. A second sizing pass with 55% electrical and 75% antenna margins removed the remaining electrical failures.')
table('IV','Scaled design repair history',[['Route','Slew','Cap.','Antenna nets'],['Original','436','14','3'],['Slow library','1','1','2'],['Higher margins','0','0','1'],['One local diode','0','0','1'],['Two local diodes','0','0','0']],[105,39,35,71],14)
p('The first targeted diode fixed the receiver on net _04615_. Rerouting exposed a separate metal-1 side-area ratio of 473.22 against a limit of 400 on net1504. Restarting from the same checkpoint with diodes near both receivers cleared the antenna check. The raw design required a local diode at _4612_/B after margin adjustment.')
sub('A. Extracted timing')
rows=[['RC','PVT','Setup (ns)','Hold (ns)']]
for row in csv.DictReader(open('results/signoff/'+runs[1].name+'/corners.csv')):
    rc,pvt,*_=row['corner'].split('_')
    rows.append([rc,pvt.upper(),f"{float(row['timing__setup__ws']):.4f}",f"{float(row['timing__hold__ws']):.4f}"])
table('V','Scaled array worst slacks after extraction',rows,[48,45,81,76],13)
p('SS, TT and FF denote 1.60 V at 100 °C, 1.80 V at 25 °C and 1.95 V at −40 °C, respectively. Each uses minimum, nominal and maximum RC. All setup and hold total negative slacks were zero. The limiting setup and hold corners differ.')
page()
h('VII. PERFORMANCE, POWER AND AREA')
table('VI','Final routed 4 × 4 macros',[['Metric','Raw','Scaled'],['Die area (µm²)','117,206','263,330'],['Core area (µm²)','105,416','245,708'],['Cell area (µm²)','35,410.2','102,216'],['Standard cells','5,627','13,440'],['Utilization (%)','33.59','41.60'],['Wire length (µm)','106,378','293,330'],['Via count','27,379','68,169'],['Worst setup (ns)','21.2535','13.9725'],['Worst hold (ns)','0.0564','0.0627'],['TT latency spread (ns)','0.1793','0.2640'],['Vectorless power (mW)','1.3729','2.9743'],['VCD power (mW)','1.5018','3.2642'],['Rate (MMAC/s)','400.00','130.61'],['Energy (pJ/MAC)','3.7545','24.9915']],[121,63,66],14)
sub('A. Workload and power method')
p('Zero-delay SKY130 cell simulation supplied activity to OpenSTA with nominal SPEF parasitics and the TT library. The raw trace exercised 16 consecutive blocks in 256 cycles, with seed 420. The scaled trace used eight tiles in 392 cycles, with seed 419. Simulation checked the outputs before power extraction. The two traces annotated 14,236 and 32,810 pins, respectively.')
table('VII','Estimated TT power components',[['Component','Raw','Scaled'],['Internal (mW)','0.81342','2.10062'],['Switching (mW)','0.68835','1.16351'],['Leakage (nW)','25.07','63.29'],['Clock group (mW)','0.32491','1.06383']],[116,66,68])
p('Clock power is a subset of the total. It represents about 32.6% of the scaled estimate. Tap, decap and some fill cells lack power models. Glitch activity, package losses, host processing and external memory are excluded.')
sub('B. Normalization')
eq('Rate = 256 × 25 MHz / cycles per tile              (3)')
eq('Energy per MAC = total power / rate               (4)')
p('For the scaled array, 3.26419 mW divided by 130.612 million MAC/s gives 24.991 pJ/MAC. Counting a multiply and an add separately yields 261.22 million operations per second for this schedule.')
right()
h('VIII. EVALUATION AND LIMITATIONS')
p('The scaled macro occupies 2.89 times the non-fill cell area of the raw macro. It also stores 896 wide result bits, captures scales, controls stalls and serializes outputs. The cell-area difference includes all of these functions and their physical buffering. Its ratio cannot be interpreted as the area of a single multiplier.')
p('At K = 16 the scaled array spends only 16 of 49 cycles consuming inputs. Its power rises by a factor of 2.17 while its service rate falls to 32.65% of the raw rate. Together these explain the observed 6.66-fold energy ratio. A controlled ablation would require matched activity and identical external interfaces.')
sub('A. Physical evidence and exceptions')
p('Both designs report zero detailed-route, Magic DRC, KLayout DRC, GDS XOR, antenna, slew, capacitance and fanout errors. Netgen matched both circuits uniquely. The raw timing summary has no register-only setup value. The reported raw setup number covers the overall checks.')
p('The generic validator returns status 2 for the scaled design because eight sign inputs have no internal loads. The boundary audit checks that only bits 7, 15, 23 and 31 of each scale bus are unused. Host validation enforces nonnegative scales. Both macros have zero critical disconnections.')
p('The frequency is a verified target. Maximum clock frequency was not characterized. The flow lacks explicit package supply locations and a long-wire threshold. The results establish a research baseline under the specified open-source checks. No fabricated device was measured.')
h('IX. CONCLUSION')
p('Exact integer alignment makes a bounded NVFP4 reduction practical on SKY130. The measured schedule shows that a 16-PE layout alone does not guarantee 16 sustained MACs per cycle. Explicit service time, interface width and activity are essential to interpreting hardware efficiency.')
h('REFERENCES')
for t in ['[1] NVIDIA, “NVFP4,” Transformer Engine User Guide, release 2.16, low-precision training features.','[2] Open Compute Project, Microscaling Formats (MX) Specification, ver. 1.1, secs. 5.3–5.4.','[3] NVIDIA, “Quantization Schemes,” TensorRT Inference Library, FP4 quantization.','[4] NEXUS-FP4 Project, “Phase 4 layout handoff,” GitHub, PRIY4DH4RS4N-D/nvfp4-mac-pd, 2026. Final runs raweco_20261228T001525Z and baselineeco_20261228T002114Z.']:
    p(t,'T',8.7)
page()
c.save()
