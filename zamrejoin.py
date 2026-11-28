#!/usr/bin/env python3
"""Zam Rejoin • zam2109 & anyne. Python 3.9+, standard library only."""
import argparse
import base64
import collections
import concurrent.futures
import contextlib
import hmac
import http.server
import json
import math
import os
from pathlib import Path
import re
import secrets
import shlex
import shutil
import signal
import subprocess
import sys
import textwrap
import threading
import time
import urllib.error
import urllib.request
import webbrowser
import zlib

ZAM_ANDROID = sys.platform == "android" or Path("/system/bin/getprop").exists()
ZAM_MANAGER = "https://rejoinmanager.zam2109shop.vn/auth.php?action="
ZAM_PRESETS = {"2753915549": "Blox Fruits", "4924922222": "Brookhaven RP",
               "920587237": "Adopt Me!", "113814738390716": "Untitled Upgrade Tree"}
ZAM_DEFAULT = {"dpi": 700, "settle": 12, "grace": 75, "poll": 6, "retries": 4, "tile": True}
ZAM_LIMITS = {"dpi": (160, 960), "settle": (3, 90), "grace": (30, 300),
              "poll": (2, 30), "retries": (1, 10)}
ZAM_PACK = re.compile(r"[A-Za-z][\w]*(?:\.[A-Za-z][\w]*)+", re.ASCII)
ZAM_FRAMES = (
    'c-oC!QLf`UuKf2Z3<&;_AT5A^fb4%&BUX_V<>d68^WMyKpN?Y3kxIp4k(xv1Z2B|1^l{&JZ|m=U{ox*U{c_GJ`sco0F^B$Pt'
    'e4>D(wDE_jQPwpZvE?eb)6#m`}wqnH`bSk%=K35HKPAep64mothM4ov-534q}d<WrSP)`_4RHt@msyQHL|S1^@E=}Zr;N^ro'
    'P*{)pes~z2s?q=sU`=7wCO9z3>|R=uc^-t@j>djlf^m2VM8ys$QVfZdbJNqtEpZI{5SGh3op9y$@-4u|B7c`<?3-&!=?1Ez$'
    'oB(Mxc!zPz^eV$olg#>YDP`qAI$r>J`GK3dk-()Erp__3?4*RGG*)}Vn4@DA5c<tNwC>+bG3*Vno3oP%-Y^^h=l>T?$z)4M('
    'G^~ozA*jTe+^g7FD4YDggpLMf(lj~75{5uA<W`l9%d)=~50elqwiZJ-I{<ALK^$T4yWL<LT16@zF`Zui;a6PBmhSY}7VV`-u'
    '$MdPULY=(Untx+XyKBGnE%?W(KaURMmDm5Rue9oiEBdYF4~&m&-!-0d$G7jdt^bRAFSwocMl)R%_k*AHX?1c`%)9)VKfL>O`'
    'KF%<%b~8<6#vNlS<eB(KF5_Yoa1$+=(o6T0)J}z2QT8cb3AR1wBMH2{EJFM^(onBe2%BhLGix&!PW<`AALgpg!e1gl`p~MH7'
    'r@*uXHR(JlTES^|;3R+raO|e}CP0&H9LItWN8Ozg1nov($LwM{lI*n=VM;LSM_u*65nAYl7;#uFok8j20T;+wT0%>r{Z6n4|'
    'a9v5G?lD?_KWE(os6^&Y@Ay?vYJIy={Q(73ex$_0->7ZYB}MT@1(MXA^B{M~v<Y4~?cIvuP}w{rbRfE0i9$zVqM4Xiu3@%w6'
    'n^|sg3(6K(mKC1$V{%(B;MK>K>I`Fj{0_w5`kgR14h#al;VVCE#)P;`A0?^m9(6<H-@qyV&5^N507+L}B8}10-=YkV`7VGAV'
    '0vm68UApN?CU_~5=*{VS^tC`cr_9jH*Q&RnF!Zsn>O-W~+g8l)!Wp)(T;Xs%>-9+l7`4`C<BG;K#bC!9y|bp1Os}F-d)>==W'
    ')lxV@FW`+UFCwX+tyX252WkVtz}Jk8Ju01*K1$&uUbEADYl^X?iJ{HLtSrveKLIl`ro!Jr#>~YH^WVHP2$RRLEOTDhMVg8&+'
    'E+;&1;L5#SJJ1#%=2}!vg-;gU3>~F|jDu6nO}JPrkCwF`IovkU*c=0#Fp1^#0P155_cejOPA0HyHVQ#7*1aOTSWJ#?<+vs}-'
    '1yS*9a8)+$y;=Nes$I-rC<{n3@Kq-5=%llyohDd8$!bGqpi)C=^-7Bp5@U0<a!ku@>bEWw)K3IVF=B$aLp{+10TASL}yoTFp'
    '2b2{J){0`o-;LX+~9`@Q)Bo<-3dVoL4a2ho1k1sUPb<e9gf50+uIEcGCNXbJqSaSlnC%icROT?}zeN!P&8bt&BN*xXK8nfG2'
    'VuCm^n|Kf5hgQH?k6q_&eF6<gN<bU+;jM>GXjlwQ!C?ZT);Fy82U21nrjwhbL{Xqld`3~EUwa4cz2hB}lyofBwR1TdtTzEEA'
    '?Z`1qz`O8hXMw*a2gwp@*pK8YZ^CBa^lcONr~c!v9a}C3@l)7ck6Q~Yn93Ow=Hw8j8-@lK)cq+LY0LqtzseT8Yk=4+XF#3ml'
    'dg?PIvsXegG`$*x(5=N=gni*faybtVBY>LCxf#1)1S+d)jto?)eY6%K;=#EIuE9;p?_P{vH_p{ZkD`KA+cZKPAx|1w-&TtXB'
    'Q#MM08S=dU6w!F(`!iACM@kxj1XhHr;Z0&)l1`~@YV8~2)pib{?K{izvB7R2a4oiG_n)&^+N3j&;g60C{gP%>t$OpFaEDSd}'
    '8y4t^>1dAr1q-Q8uJ7VqMP(sk$P;whAoKR92-$;fMooVF<l-$^>%O)12**o|;poDnt$mvu3gpzqe$?fE*w+$sXprjj=1hJ^='
    'E(LI~xSm0YY$&-W-*^Bs*8ZNL<fB}SP_i}|gOZNOVd9Hzh(*T@+5jl|II$ot;qI+Gr0H13H~JI=^h$Zjnh*vhv7mK27hn+ZU'
    '_nXmMKYAE$dyQ%p~SC@_=ZC#E-)2~E0I8<WF{y9LHK;qU|VU`prkZ|lIpSmprm7R>@XvsB*KgW&J$2FUr_SdKQVZZ2e)bU2O'
    'b0?`7zibf}{U{lFuJkj*ADBRQuooCFd&{;23qHW})lXCUT<$U{hSlI(E$z;DBnbJ#&3Y*jK>b@HWlvA8QF)fHIQxPu0T=TMf'
    'P7U6t<iYPy65Ot=dFu5*(Mre;?16!C?Q8|heuVvMGf%BN*LBfzo1_rM{<HyTe2{O>So5bqxWjy>I$-x@JV)d{|)wQu{z7Z5f'
    'i98xS04{!|QRNv8^uCC9t!A&S2K`Ds<2g45-(%?j&dnE$jer;un`u#<KLm2Y#NNMDNh^4f>LZBH&mUPLk4}vezacFVf#sCK_'
    '!nB1B+E2Q`7y?p<VhmTI&Cfy@5}hNU2OVsG!H{lZSl)P#hMR8nNt8zUIwLRr-$g~0Ua!CEx2w|xYzQdPl^D+Y*_-UcMXa0%0'
    'Zv`FHyGgPjGh`0A4<s%a4@(ij7*C{A=c<6jsQm=B`LT=!nr03*jK|iuEs<yG)SvYUef_$n;VqID2b%xfT5?@ivI&joRrkxF!'
    'cEkD8cC0SmjnhnG9?dN;LN1izi}yNS+KZRuHU883Pc|60j1{O)0UGwF*noUqa+)lq~L>q|mSg&sq?k4`0xnnCp9}Wb}y6ZP8'
    'b~O6QxcTWLzVu}aPW=g9$%AixRjW4QdWUvaP!6|;KgEJP7PiNu-=Eups!B~a436A7bK>jiHpaaJ-qf?9_XT}<l{M}z~me?m!'
    'OCGrYzN}c<2k%qjW#QsUwtp+q2@;aHqmupJP1axYMVo;)gUu0`gWKnErs=8KR(4{fP&}fh0f^P4Pd%g@vUR|*TORu&k&rcEq'
    'tXJqlD$54CHL8g^N~1DH=}*!Pn(>XPtYp1P`3R!K2^DV5OwO^1Xr^pd0$~ecg<!W>&wdS%Mj%k8qL;*T#>a8#!EakHj{s?6('
    'UV-H2#2ay=Z0L~ti(RL;*qlw9a=IR%x3)UwV=0p`Z2|2kJ!ulR9(N(;O_vZmCs2^-h(5+!Q8CXZk|!j*DEhi!l+DU8`bR8$2'
    '5aOg}U2Xf#f#&?Ges}FGr_uZJgGae_TZRjYA$|5F$tofE8N?r&$ta6ZB0j`iPi?b2pZ3)zJ%w`1~x_F%D{B>uB8fD+z=BT|t'
    'cdB;Y_28~}X?B|VXYVax(pqJt@x=*^BzEo6}%gOY?q7_H2LG0HSFusu4#0imP?l=wf5o4mbXu#uYH{QmkIN|?~`2xn2Hg`ex'
    'Ix7*e!O#u>m$bg(ORlcqqZ6eOi|78;9u?O~H`T#meVTgu(9O)co1x<hziZdDxKs@+xuqFZ~#R$X~Mac`og*ll*TysnRsBfmf'
    'Cxx~vKTk8A6;QSQR)8fCK@}T&!RPK4W?B-)Z@b{Bk&tz)<5`O<mk=dYChA8v#RvO}0)d*K7P^*By<_6Tre!sEfD^lSZ3zx?g'
    'j1g+jC@_${-LzL1dnq;&mU;8o_zu$eoDf@8K?Xjj3tV_KNML=N3Yn3T8S+L4?s+<hA`*Jt_>xe_?`@=l(lAM0T;&>TDj~;X-'
    'KQA`Gtu+H8N+AVo+klV&1W6HH%}}P3IBF{3S(13ZbOfHrWnJFMGE(i0C<AEHh<rJ_u4I2Pr}<0+i@2v^s31?;vGw?+8*Pf|N'
    'IuNS%%oo`nhV^Rd-8Ht%_{5@9kLIzp#hzEzseW$ZsDb_JAlMqYr!wN5~TLXIOV>3MwmA(XDq#8s>NyF!WWUnN$9WmSK@g|1E'
    '{eOn=v6w6^hzGrW4^?Nwd`t?u|K?W=l{5=GD0!C*f7Ms$LRS-(z0=;{B!yN|*23u{X?3$NjrOs3%NI9TnYb+<RNC@%lAmt^V'
    '?kvc`hYl$DEq8neDc2X(Fk<loO47~!%}OvDy17FM_oE-IL@dds4_dgxd3>Y$m&Z2(>}Gu9sw)GWwd|g%dz{5LT%6+Z&2U!<%'
    'oB<_9-~Y;DtaRpNFp>X;v3`~ThNPg1UQfU72g0B<cM!Hfs?e72RYAxG54Sde<H{*+2}T5t?<fgi)!+YZxG<XbHQ{vWKfH5;6'
    'CA%5#IoXOyQ)|Ta1-xMx=ojfQ#+;<}tOH(S+f1Q3H#jmvRyX?=cmOR0h}K-Q%0c9a(&%KU|o^YJ}h`S}adnR7B$&BycLoy}{'
    '>)=7|0q0T8+9VAmBazH#Mrfl`DxzafOXdl$kGmzG_*OwYmm9=R@B2yR%d&z3v%i*Db8`N3^Xi5jR<e3J!Vx(2ElN}6Sos;@^'
    'XB%1csUB2WnV>>js_&k9F-_YE;L#t<e6B(Q&rydEMOlZpI$mT{w_<U(4zvG+dP*sk>mKoA-j`2-B<C_gbo($ILF_4mA(cCE3'
    '8NPN4H)t$j(u`2j5F}!oom@8vRVm*-l&38JgRg8GOVn2qsbu^EQpwH4k6J8^eMc&pWPTbeVQy;Ok9j+wRgk?57|&pbg6mFt='
    '&p~m68yApBr?H-rVIt2oe`3@eI**;JT0e^Z_2Jpv5N^jwTvBFWlED$$$GWv&MFPYOU2_Jiq6~LRwIw1-=n3Hl~xSd76Z3SjR'
    'nP;jDu9|spQ}WZcD*;tDe9_2gpnG*8}{nLEUU6RGKy^X@G7z5IK_A+aNA--PLbfw>HuN-t(MEAc^6Sbm{uAUEYYrLk{EWM63'
    'q#C?BjL$mnJJ+l-ZbD4_s?XCq}wx4a(3P{pKq{^#Q$hTKszPatx>`UK3R<_t_>#2$jXVY1xuu~f1~W5rU*$A?hx^!(2+p~W8'
    'FP9-0F2tx7m2eEKL_C%t0D)}q@lZ|J10>6RimH$}*PB+>0FuO7#iP`P(&9~XrSjqaQ2S!&ViI`_JyV|{5nzyM?u7EI~Lv~dY'
    'iAj$_Ru7Fv8E1Eg$2PmtDZ70o5xg(}<E{Q7yQ<l>9LeDMrX?wZ^QE(-B#Z_}Oa|ZoA-kH+0$*#{$>4SdM@T;u*nSS#b&O<o-'
    'DrT|Xr$oiCA-SjS<IeQ+%yHN)Xw0XvMY3PzO^vJIiJKzo=>w}&43=yoQKK|73kE>yU`hmnAtVvXY~NX??Kf@SfN1W2o+s3IC'
    'VN0L^8OVjkPfeqgcr>PlGV^mB4V?_$n6=9K>44ENj)435y&6r8Tl3BJS2%!rfuyzyLVFpip(4!7MZYHCpl{N6TkxH7fQrvX?'
    'g)Y_scUJL|SF<g-&a-(c`EyQV8=T2lV@m3+&tFA)S_T7#D0ZY?-^2RPGn!RFnZ&d!k)rqYU}J^6*~{EZstkqlOrja+bV)koJ'
    'e7tBBDTr~jJWH1B!!gpOb=J}gmX1AP=8P;xF^5qC{e&>S40+P32i(K%AlEPf@Td=k8X2<~~w|FiXSJuFJo-)gjoeT~I=F9~@'
    '9^fb?Ib{|+#H5vsAGu%+a4569+-*p@MSv5@pP}g9eN|d$MX1LmI#>}{NX2l}Fp!RQ%ilb-BpLQ{ttxe^TzarLHzLUZ?sv`TG'
    'bQ7e2cmwVqZue<;%u?Z_SE<fyS`>-?mj(#lVX%<g01SZeJBoS`UTrZrA(rQ6U+s-a`5%yg01C(%S3*vp`u_tux74#ao0T8u?'
    '<Epxc!w2rbFD^5!?R$9EybswlKR^x1=1oU?jd1kJzErlYH;Vp!ODQkJbO34E`$@T)$<JZ><DX2j|#ox!^Axy6(AsCE;<kpkd'
    'lWjK6`E$VjY&Q2x};^gOf5cpHmvro}f+RY*++_Y+FAVuP88ZeMF;f7Cf(zKKEelSWM@yE24azj;fxOlpk&4JMlXDZxrUb*4n'
    '|jXmr1mAqI<@|CRVp&$9o{=9r8<76eLRra0zajoQJC5~;gWX<--{*0f=-~baEK+87H>ooS!9Txr5S3=<$i%qjR@NT=mO?4bg'
    '1|u6QAQH@pbbtxH8!WOxqB5z7&6Q?`2r`sCRE0(wNhWn{O$M7)_SwFY(k%P4uDjqsK}=_tK5yg*Ev>y?1(!LubPxS&&i-tF8'
    'xuflY^6gDQ#rzgAXAn?2jfEC2ic$M*&q1wV7i(cOwKh4(Q_t$TV^G5daCOmnl1L_VoSQdvOgsUB|kJ<SPOsoO6v2UP-1l+Z('
    'm8P<t^E2GT4O=x0T=tC0og~rD+y6HIvOVz%g4%KWrt1tcp2%FYK8kS=3B+9o0$x0(URVF-e`W>m9W&r$z1a>38yT{Uy7OZ7a'
    '#L>knJWE5ONS*U?`VwTdk`#Wz0#9LxU5EIYu#v_7c?tT`D<91Li}YzLIUZI$!L<AjpHC)!Hdh7x3d+~77QEon1Y2_jVFeFh?'
    'y_4OUH>%%09enbuLAl9tk6f3W3MoTR3cgn7$C1xw>cqJ{^2yg%b3MKHL)v%SgQOs>65Ed38v{W!Ejx@mGJ-2z-N_;S^{cbB+'
    '{D-!ZPNS-7Iz8D+-YzpFfLM_N*3y!##A;F$S|PjE^0lCMGTLk<j1~T6E6G>RwvzV$*h=0YMpI7x|7;~cp@g=Qnq}7lJ?Zo9D'
    '={$(WoYhDvslM6IKwkIaH#bi;kZSu6xdPpKh1K#<H=A0f15yO84+fHIf><G?hGZf(UsjyE14rhNeScp6SX<a#-gY!poH0&tf'
    'ss&ILv;W6?unNa_7R}3?+~|`jNru{VynyA5bzgvADl2YA2K=R`Q$<wSNBzC9<KUmXyJ%Mw$l8_cUVIP|~NtOh8FE>tIfxXJ0'
    'Dsf$1vqm2`)aRw3yclzetMAB9Tz^YqVv5^N{y15Sq$x!Z;kH>^Gc32ZF}CE=T2pNDq;X<oPRPdSt{!Y`w?0@$i%Rn-X1pd^I'
    'Tb3uQSRs!!nD)P2Nja<tn#~)DgJli)<P{>eH|A3OH?0x=*lClMn-%#@TH<Ud84=XvK1l0~d9BS~DAmVJOpc$;@>y$5PX71hS'
    'KdWVXxJsav&_YsKg0sG>>iJxcZ%ucp@I4JzU13oJab3U3w1SeYZMKtGvQscUw33D}BZnxEOJpZp!swN%`Sz8SxoQQ^5uyM|y'
    '13gl_WiL{S6tcjj#r4%%6EW6^~P&^F*t`P5sr*;K*<Q{c-Qtmys{!me9kUjyQJSYwUT5|yQ8*u54KC+u)k<L(<)g>MVY?GAW'
    '&UB*T|=h#tOP6NHZS78ht~OY6Y}3sI{HVXrCRTG=wM$HX1w?b`8+<o+5*whN+ib+soTlVv!AMb3SAx;66$ZD^z5}wBah@l_6'
    '|dhyp6~D?~v(<1}~3bA0CS5T#g%l2R}hqU^F83_k553{mQLh~l-q+kxJ40na}}l#)wrSS--qNtoXuO5Gt!(rovY_dBXVjY=O'
    '2`nEys{EsGs=`nyUfFfGAIt|aVG2>K1xV9oo5gUxxFlJU=o?ngC$un2%0^1%MgN4LXH_KkNTLxNoaKB+VL+YPK>frQe+<ntd'
    '8|=bi=EK5hz{jSSU;TJ9STnVtP3w%YW8}-e#>zFneo4X)U3XgXv2~c3=UBNcI?lgd(^D6=h6(t-qSoIAdjo^<V{lhywH_O;t'
    '1AX#2kI?<41Rx>-k6U?A%~ihD*_I4l^lb=o`Yp(>4Q{KD*6SiHyHW3*p**5?M-3qA&YK13)caoHtB5meH~wc6Nlo3@Bp2<KD'
    '%yuprt)s{MxhCn+li#4c{$f3Vk>A3v~8a*rRQ*=Y02NEk|MZ$wXsEIBrRzHTr5H)zY@b8Re2B$ByCepkDxiP)A=ivio6~^U0'
    'V#4)zTUg^QqqZLYyJC5HYO%ZH>x+0a494h{~-Ov%qFxrz8S0Q6NIES1|=?-z>d20Kllf>oRiKncW`vt0+A2t*dRu~&qGggnY'
    'mCynQ{A2R7LNTjzk8RFZ#RN9!>h182d);#^j#PX}8gFZpJKi{i!=BzzQl^W3=DXIz&uwMJN=pGpR2Vuk-?D(gUBWo3l>bwI2'
    'y)G;dfV;Q|37&wG;eO@iq>oAw^wtlcfYN{kDDmgCj(THU@#^0T5@ojf2H2+iO}j`>3(|<o<=<#}gGFXUU4NQv*1~@+xzqoZy'
    '&y@suGU^qj>)7?zbjExPg{E?Yu)B?_4~ehNQ4;@U|Yv@8|_)|0@YPR){O_cpuLGjzP78utZrHJ^=X4+CkP*`E4rZRE^8V5-N'
    '517#B6Bc#O$DI9}MAu`lfJq>cRZdb*D(XqE;pl%WXHLi{NUozrsiBC}tZY$NC<qN(r_=U0qZH*7vMi;#9C;xZF+hg6PsbpEO'
    'vF*f~}W(rPQZswcVjQ$$c%-I^;_-+|S}(&!;{O<oX|bTy(Cisi1fXV2rgdh^oIcs0RI*>=SqSbRsU#kN&jr%49g%)*6l=Syp'
    '7IUjY`YEI%XEb#kgNbJy@%*|GV(`@(WX54_R{Nk{R&4}J-kLhI|?{?A9;`v>gueKqa(X>F-t$kW!A~A2)wJDFY$YLTfHv^Qe'
    '_R1OQ3*UMTUGA=|HRv#@geL7+#kn46V-cZ!Y8Lqk(Et}nTNN$ocU?Rd-}1CRVvSGRm*rZMj)y__ESsm4e_@$gLfK}ldAf5`8'
    'u9nsdwUS;I+$&#J7wp%gAa?rH2nmV)IA;F9vq#I^{OJFI(+b#0Y}=mXSqcMO&w)iz8D$XemN`Dis?=`*G*~;HREYktUl@a+m'
    '1iO+ih3w9(_*5K20U5*jqnriQ-o;X-{Rjlw!mX4_r0d^sFmCRRIf*%o@#qY<H}tc{~>iM(mblvPYX{n`-Q>*w~-#?AUYR0;Z'
    '0DJ~Vpb2Hl-psVM}lWRQZ%hE>FFK$<y2yGx}FaN5~+|9Ox=+g(GrnY)EC(=`5?ktqY&ZcrW_n><GFP@~1BERzOpIwg#aO?ZN'
    '=t=y%30(JqMh5oz3-l4Y#DM;k2UDNZemh>EHALJ7w>4|5Np5x_p5We^K-O<P8MvJwE35CO6!DU5~#~vD1-ah<l3bY|matADp'
    'Pk9aItNMUnQYrz^_a0;gTqT5es?d&$64-uiX$Dpp74Hj7=n}FbpMucMRG2(d3LAqdwh~uWM=T-wO@sdKR)vB#WyogSuOGbwR'
    'Oe}IifpofO`GFR<B-?($n0CNy|Q+$;gRAGZ=^x?dH)!V$uUuTS835mjAKTJAlK$!@;2qA%4S{a6sT^z8}`j|ejZmHmTJRnYD'
    '{Gz2h%9y^n`UvEZmN4C6&XkKjHN7Hg<hB^VL{fN8lb2q*3moRRB5i8C9b<TQEUwYTPgdGwdF|EC*FUOl193{1?fBePd0b_Ni'
    'JUu5P7??0hrqiRR_BiQ(Sb;q2=d_!1ywKj$9FNit3@7VmRGT~P1s5_1Aea6t0`o>6NDs%*0a?nqgQOmDuxjSk7JHks-Ze_TY'
    'PV5yx@(h!xn^ShD4H88ko%~k!b5Kh!;^}=g#DV8Zm3fcP75eT`3w&o#<?9vH-p3CGH%GuKvPo3fUQrzr?8IATljU{iubA*J)'
    '?&+;XEqba{!>Tt-gl-2!Qa;3_BywA}@8W}Ja#g6*aFatYd2^y8l66J`7HS)z(TkdMgj0@nw76@jwsq>8M}<`;R=&5^I=4WeU'
    '&giTv0_BAg3og7sIMOlr!NYv)5^@JeMHY%;J)JTCFyeo^OJ5k&^lWOz-tpLYp~sbFe<V750?@7v2iM1TbLH&T&(c11#!h|uG'
    'mC}bIQ(2Gc^J6$}UK5dC)l^qeOG_F&dfPeS!sI7I=40a$6fG3?8vX<9!Ubg=L2X#O_dlh0;Tty1G50k$eqYp7wFb&{>zXy-g'
    'f!?@64n{dH3sGh3mbaWwYy+-1M|Oi^t24qH~q%N=_JcJwGm#Vt@Pffi30i1~WnN3)EZfylI?QF2tBqt4f@XcMn)Tvt?dc!xv'
    ';fKE5^j9C(t%^8?|(CJxZLJ@N(6N;`A@5>*JCvbhPk{CSLpSwM8i$c-ww0l9bdrn5|Tz0iZJNMph9kQ%%nfUzN#&z2_{K}y1'
    '+~{m0vd_m4<6B+q&K~cQ0F`#=AR`u@&5~C9d)6pk$$+)7@YbJ*WA~!b+<ak6flEuRxb!PsTn)7YXdjAl|56;OHXNvbW-ZZ6Z'
    'HskBPC~3J)H&QM;f_qRS2OyWutX=lYS6`N-xjRsr+O5VUO(6MO@>lKh>54|D>LQqIKQtU<7<>ZRU{bVlH$8_B>ykTWf3EHex'
    'Tzpmf>x)DAjjfFGrKdN!G%+1|=F}v-TLg9ZnlekkIVndwQfE@rSXC!LDxDG3^pIdl1wZRS8aoi=+>DS@B5U`<(@~-6)^dsSo'
    '#VNPa|s66d5OW5cUiAa?Y~LhN)7wdNLRz%>(Jk~PhQ5C~O_|J1icZ2?Y}lj93^ZF|yu*of!EN`JnhB=856L^N&=@5zmyWh%}'
    '**5|#poOS!x5DOcmJK8PdIcSm~$nTZ)$RAL`S>jEI=bUNQ+?NED<m9s#r?7v@nLQbheDuR;je|>wip!t};Ds!-VS!BWEZ#!V'
    'TBxV40KB;MpUEPnHi{a`zX(Jy62pG-d_XA_MaqQeP$L&vSr6yUQJWcBYVb2RPjg7A*El~9r`U#)HnSqMCk2(M`~FWTi3+R?C'
    'HjgT9Yw%yH-K)t#G%lLUrlDNR0_4@vu!e}Gs2&}tp^(HP%LiuwmnE-=JVY>h2$Fz`q&*dHW9%-(Z}8ct#xN=r*~`0tNSXL(H'
    'Jl!kl`f48ae0ZsaKv>3E<+S(+}~jS>QnJaz5(=N`_Og1RP>pDsigiHrt&0R}_Pqro{A`6$frzWI7X^c6)s~l<bugN$GCwo@r'
    'Nwrr=l_d7LZf2#!5GE50lYM}u{iXt1pO3rcL3@Xjh!jczQ<n1xxhWM^>xf|6=nIF+;Wn~x1gBte(a5<V#p;N^&h`RQA|ij~$'
    'TPBOjwm>NsAdx@QG6h_oFUYedupbDv0l)#2ePNLB$WTDcmrT|?<_}^w*LjZ14EIWw^D9Wt6c}cYJDE@b&$(ygsUdIk3d}KBH'
    'mdMU81oB*eBMG3S{eluljqCR~LvV)@%Q`ap-<HSgPCdfEM50;ib`Sl45_aqD<6tHD$lE*V&*KY9$TN;YRQtR#V!j``)4f@VN'
    'GKzooHglfh8RUVk{j9gMXtyR7y?A@bcb{HzP+UYoOAn%C5SZxlOx_@HXrT}!Q!Y$sf*_}w}V)al(0$$CI^imAz@$<41=O8%^'
    'c6O0C<O0G%yW}r`o0iEqC$uH!Hzg?)eF5GtG>UEAk!SjHA;My--XBO+%9iqOK#5O;92ZB{OWD=m${97U(zlf|A@rqp@F~z6t'
    'a2Yx!5$2Dm2ut>FMt+a_#jUhAc<>|Ri9i^CkWB3{qg@xgE!1(axswZ3~Zc7pU#G{oqjcGWje)rY!8Q&k&JTX#NMHF3H_JS0m'
    'v&@achjICECmW&ZGXC(*O?>>(WO2+p}PL{-XfU_%`IQR_(`9cOIl37WjF_&%!!}pj(E-b*Q&a%gySgpPAl5upi8JmCaV@fQ`'
    '%bVTTV02^w!f@#i!FuoB!)JRdJ!p(8dk!N4W7(Z}9Hb?82*k7(|El=C^kn6+6&wUxq7#{TYGwqK<i!{YE2f7PcKeNlYQhh7d'
    'B%9Q?B+oxV*T>j3CZb_SdZ=+S3e9hE~Ym-zQ*h&ROjGb@F$Y^&>7jpyx@$qb`sF0+}L4qTnxVN)U4T9NwJ4FTUcpQ9Comh6z'
    'p31tk5jg*s;%^zVS*#@6tmnvAiDPZWg2@ke}7KB=WYN8yl)$np%RkYASH!v?!dzfwPD@l1zoI>qc5txH5v65BzA_Vo4<>9B0'
    '8K6T^5?_v4``Umt>o<E6Tk49h&r(jY?dTGJc3Wg&3f0Un`Dh)>w*VTOhBuZMg6f|21l+87Mf>pTBv0nRrFg$u%1iEEM)tR(p'
    'QI689XKamev@2c31M(W~uStN7jpTz7!-EMW<Su07b#PYa@pep-5eS5!+3LUJ(n(pu^(gJ5d+ifoK-J?P+-Q%@al=L0pj3Ilq'
    'M3z&=YcREDaFDsP(B0D~*_yDG_At&{IVH}MGga2v5IsC*qA?&Du9M7}w302nZt>k6F2k^3(ghkB?<2q&@%b%`syLRy^wPuQh'
    '7OUJ{KO%{Uc>~GP6&1qhkuBl#ta&n2g#Os3`aFzBq$|@f{<SSl3h(%nnVVbJe7q^&jq!Z6}G(}gqCM<;6OcZWP*bN-KY`kn<'
    '=kxz=Qs_G7F?lT$qs2jEg6frfd=5zQ#Fi)}<{KL};nox|SRyx5p^2IfpKM9?nc6SN;O?)4j&m=q)p;KZSPTK1PIscjy<F%K`'
    '69v;{a#qRC3MGxiMU8azYU9Ea{or$L?X2_yj}c-p&*#C=j`Kh-SH+c7rqTs!W;JBrV607IW4q<-BV21nZ3*05tx_=0k|#u1?'
    '*z-f^t+TxXW{P5^#Nba6|^Ieb(M!H#jd!1+VO{P1=Z6%(}&Br><jRqF7Sa+%RxZDaK;yVT2y;X3qlB5fG=3@bqI=L-;rcx9l'
    ')wYc$JE?JNe+1o6S8BUa+2(8xB`JYpYMeW_+}^9CQYU+F-Uaa`yWU1GJ-|^MGAK6nLVQNpEIDM?lo{3M0{8l$H<2ecZ1OJwB'
    '_~r4_<T&W?N;+bMRKpn@inpc@D{lvp6{fU|LIJ!>%E-wy5FLMCeGOkCSU0va>p@PkBfauZHFHI|H!Vxd)%RONkk!g@Hp?=6N'
    '3*2+rfPO;1G_0vfuE$c(hD7pXHW2NW}7&Wn$atZa@o3WSmgqRm|DIV+<B0R53cCXK;fS6&JD3c9B#if;T32d3~q%CEJPWsfV'
    '|GYJ}((`I22{7i*PgvZ=Nd)KgMt<<3UAv<KOk0SEP(Z26tq@}V0Gs@JG;u;aY1F1U~_*?Za9fqu80(fRD&q7R5e36qtgE}Cz'
    'Z=FB4E`MS%7JB>C3D$_fcm~V3PI7woQNqN=^xUp=pdVdLc?)BL)+jf5w8XnL0po6KE(OAE&25D30&y~h{{yXXc(BX(8uhr9!'
    'v9}gL$!i%~i|9PqBD~E2?1k4Ek&TouNrNMmmozA|Nt_t8A36=Q(~glzd$pX(>HA^1Jmgo#7Bt^X@seNhjeS)yc+%{AFjTUV{'
    'u71Rkk1NVnAn<<T_wccT>5=-3xPPljmz@NQe7kwW8`CGr`bVDw1l(<QgY~Z;|$*2?71DQR1CLff5b_bpZ+b82exTFx9d6{Q|'
    'JoZTCX^5(9HRa`?lrAM+7gT<pps(v=Vo=12QKe8a3PWcMMZ3!|)RagJ03a&PtDAWcNBc_KbE$z=H$YE{?f!v_w2XFk&woJi3'
    '!}wT7;H`bthX+2K|-YQjcfx?y$JzyrF@?<x};EC>2Zm{jKxjt|fAqmfa*CEJZ9U?u2NX!g2kJ;rQJZblR9E!HGh$u2b7;ol|'
    '}U#66e2f<1t+iZ4G-77fygVOA=$IAFgX%Z`$VG<>KP2B&!?(Yc2`@_&zVzbK9$j9hEWmm(J%Iu+A_u3J4T;uNqjwz?TH<P+O'
    '7Zd@`kfX`ONbV9Ap1NOPYqpV>rHA}*)1*91Myy}ypXeo;O)_qf*vdtqaz>&nO4a(dv*By0W*d*|I94Q~Ww@+DStFzYTajrRi'
    '1ioVypI76Rv<4SmLw6Ec;@y(rw|2%A{DdDEjBc>{_%*0DUlws+_pzJ*Iouaa>SN<9ae7CkUqDf?zCBM<y6uJ81*I1Tcf+*#Z'
    '4lxrO$t9C0JI|0TKr(^Bj6RJ+6NTI4O3YS{7)P?p9q>c73pUfKrfaE}4`JZinl%xNIyZ8oa<n%-=RGOA{p_VW#Kcdwc~rBLW'
    '<Hk?CS9-a8;`CHLzv<|DwNUBF9dOPH|k@rUbv<N!xv?<{e;(f=Rd`0?(JMIM`7iH78?sdJi&)gjhKupj+r{=TvuuU2<OQtz7'
    '<Y+uR9E;IT{Oca?;zwRu#Z75;4AhVW-JAnIYm%R{daZ8TDE^q7BL);z7axmyvy@wnkbKsDJNH8AfYOFaLmNXb&u~9&Yq~b>{'
    'xL08e#(A9*)_pYGWrnKT8ZttOMGAoDBM}Bo{pbNC5?FMZ`_G;Dv@B&2c2b=aL%VIdb#CyIT_w5^`L}3MX=jI;ZrvsR0VS4!w'
    '?{#1Jo<@>leY{d;}va8ljAfN#c6e#T+v<}9-?PrVVqY}C_Or`!+M4^D^Bc=^MkiyVbVZ(CeCtwTK$j#ep>s~`k8881vP}|G}'
    '*B2AQm!d9+^BVNhS03>hkmjqUwBI@A;T>gmeC2CG9~G9`n@bUDO^sXsWRDXw>6uN)wBaCv>VY&W%cN$8@jadG|)R-#L&-s9C'
    'esSZii0&$8<{8}tSflw?u!VzGX<>V;Ld_w8#t^jq!w<{hL)<~p9ixyR{6G+%1AI4AP=l3h2W3w2bwHSdWGvO#a0dL1}qwM52'
    'WEG(KHxmeVL20S%6ad53m5@pz)CbwzuHzKzi`8P%085{`N=2_6!v=PSnYRy?43$1|3GB_p?L~94G2Rp$FYQ85`=}S<W;)CVP'
    '2Ai=Y>O#d+Pm}YkoA>mc&&^O`)52pE+W&XU5=+Tk5-9Y;?drz);RSE4*fuF)oX`2nGe#*4Oju&5X9k(K&5iRZMv<r&v}$GmN'
    '#QD{Lwz2NKQdQ_55B<*f?n=e&Im9+Y;FF8=DvwV&}B8BtXF&*PN3{fj~9E|{NNzJbr)(~OB4EXeSuAySbbNSzSgh|27G-(%?'
    'D}Ptmf$GP(I;0Hv1Es4K-S4n|YIG*hqiGC~x-Z-gj#m(dAfwSLWY;8|Nj?5j#}GJ6E^dhxrWxi+s7Pv)gry<eWEc-aMbwPXA'
    '$?$EnO?$bn$n_Bh?fYKp(yIfH{km?W<$m&BXNED5LF`tE4J{WH9&k+-q5LtG}lfzvqeg{afF33CyREJRU;Ff)1_2bYZVuAj1'
    'Tp&cIH2xP;|s`e0jJE0`oU6HY}O~Q=x!y2G;50GeI{|P00dXq&n>_>w0MX{orS6h8U$(~}<jPoXCWAb~Wuq=1TSDX=0!ppe='
    '9_)R{A$LTIzFFH#(+%_-7uM3uT!%B{C3lD-hq~HvMmW+xFuB7j0){XT{W5Q@G7y6lb*ceN7WS_Hn;#WmHJ*EBle8h98Jq#n4'
    '0@=}!h|2{lC|p^y3@3l4dpMngT!*u{bz%zDp`eV|HVqim*_fVhZ(5`XZ&!xj$=*xp3^9Rjg+MP_LYqD4WevaPdeSY=nuE+7+'
    '++@`tz~u!M5crZzsiK=bDU!4(TqkKypCOi)@@fv=Zaz<CU540vp}otWxpB*h@}1!VRUq&s#Y$oV@P@&dnwRZXMS8Q)j2M_i&'
    '@hkhvGfu3o(&C~~K}DXZ+HQLAB()1z*krslS<_snSBS=#*#i8_7kb_dou<A4%LNdxbSMgrnptJs{jPL{Gel*l)f^kke*{ho$'
    '+O|txAB_k=P&2=B68kSMv#CR#Em=nFZah^W#);;n|_U9Xo6*89G`f2ps-QFLpO>I?BwF|Q9Iu)lRzM*8ZSu{p0@+hY0=#M;7'
    'WDQnwqLifHe<y>LCW^XQE0cf9o)kYCI;HC7cV}P8IJJ_P)jpdL!S_gu%fF!{JZe1FtCKJN(>VVU$bT5;dos=^GzcbkpURlf@'
    'Bhm<KX#0=OY%Yup*87MWc6j7cM9xO`exk?BL{BueH<uvu#!HkKU*p*@jl6xvhTLv_3?s|X&q2o$`wSb6Qd#+osIJz;CSN-oa'
    '-cwltz=N!lnRi8)uWf#KR2tz8PadUq>_C_c~MiludrTD*Q?fOhS^KiKrOx@X%oE9Kd6dCNntmj5xWV$L=0aZH0$yn`fuKw30'
    '8Eh1II2{!WdxIF=Th{|<2K#|mBhwDYIh79dZpB-FIFWmlct%%$<z;w_V=7}_ShMh63{9zB*7NVLbR;3%T?C7d7cOv2!h5h>%'
    '*zT3(OK4U@2sM^a%52L9xNB<a1D3OUnh3im}LwlTQbMd=rYuL(?r^HI`ai3*&U}zrC8k9)v11FTo{g>Sp9dpb4R}D^_R4~4b'
    '^U|5lbsOnvQKN2P`~JZ%;;6<t`)e~gDuYdxxWkv?<rVk4XiUDKWcCPnjy7a7H_9Zl*g;29PNNiH^g}CYJ)EK_>e^~Yc#92my'
    'rOPyy5GHyPV8{T+TL1;$;u=T9SlPDk*eJ*$|R0!_TFlq%@~%Ep$wt{0-K|LKGPCawu-BzWQ{#-i&~G46l}~itifaTiVAI2IG'
    'q3hivD0F-u(%U`TD-Kew#gJXK+N`#(6uJOFiX1d@$Tb_NDr-0B5&1(0p#VWLX1X_K$9TEV3GBP!bKHfZKldl<f9v*5~vECBz'
    'Nwsn|$qDozg4)+)EW{ZlU}QCVdwE2(59PhbBhWuone##b}%x7V4@MWc4L&y)^UQndk8)80G!JDr4YR&u02I4gW#!pDt5to~*'
    't;}<J&f7?Wi633E#1vq}3(fG5RZx>U_NXg*a$o`$k$lm*hnRFwc8})_3N^m;vaUMaW9kiEW?Jsj%u8X;t#JtndkrFjH(dY9e'
    'AGw$4YN;)=>-$k35S_?EMT(jZB->K6j~;nvOL)0%l2X8jO)ZkalzDo$2V!kix8r<7D%X2M9$E>TBF8<jzkyh#vnw#EiX2`3d'
    'R9wDG%VpE#bdj#R1?rMbW;K{8CD}1e7o6I8`Hbpl|BXgI!T+pwUW$Hwampxf<<_ZM>Tk%>yZn--%wI!L~?-kZ8#Q+pIIvr9*'
    ')-&D^b~^;Ur80T{An%p_SZdBui}sX$<vl7JA;1*ij9%Wh>ne+4ZBkEi$k3LC-3xuL|2L4kc~>I^upUx<U8H2hBfO2dLuAr{T'
    'J)*(N8&sg=l#JqZ#YV^Ex_(OBn99pNvxtAEcUDW^STS1<1SGoPDGKrqgSUvBnSbCc^1?c`m9gC?OZWY_zL+x1Rul9DIdT5>%'
    'nl)SYPV_h2=qrz8V%al`|-D3?)(rq6U-9%Kcz_A7k!z8P>pbZe4VVuvMgoA-WYSn<{i!SbRK4DkXXz|s|IL}sxTU^}-6h^-i'
    'P#K&~O}DFc@AYrE9c`Yy<^k!SzH7XqB>@m%(RD)xmfrMev+2F=`*)jxZNS8I>~=;0JOk|K2wv7MIh^xyY9&0`6@BNUTPPiLM'
    '>6<DOS~~37UQ%d!+DHIvQ1s%)%)l$&eIaIyWKwK?#LF((`J@Tr!7uO@Lp*w<M9US<Cp6`65#AHkeadKq#*gT1}Ax1c!Gt>uG'
    'X%E?bGCkO7qnwz=(4AD5Ya?|Ia1^VNr|n2Y45XUHFAVUzNc;Pozq!i@`jO#|t}56x@!Zv=3LV?;0Fzgd;T>82e1=FwPHel<J'
    'o0JD2m__aU_89QJO8Cg0yhw)S6<xy=8&8$IXIjKGc>oG90mU<5YtBZXu2gLddg)=I{a<n~?!DE+L_H#+;gT>l6tVO#l!?dfs'
    'E3=yAcmtHHoLAvwBD+MnjH{O;Qaw$@SmbkWUMw=PxB5lK5h0>$-(a!%kwYsChB-IKS`@7W+*=w%sA`O?@oob7%1vSjS?BNr='
    'T&`_){dR*#Q`i}&+}@s|#)5vA?`#+{tE}5yTixC8Vojb1CU3Xv+)91+Kv;jlKOL*D!Q=bq8o$c)hrCm=X>f{;ejC)}bh{>9G'
    '+*jJpyVl2c7=YFV(q~)e$yIVNLI5L9X#cz;JHAI#~-wY`IwQrA09ijc{<W(**L(6*-A^1Rt&Ww0vykRxXkN^nbCL8(4)O<#a'
    'k;$txBSOn`@fXOI$TEca+`fHKU`nw`oe%hCE_HqDev6l=vC0YlH*M7CQS?sBxZpiAHT{?cHPdA-=2x5A}O~);WtzKP76o>Cs'
    '1-E_&p91EN$->*9;mtOH$Q#&zny+GxWec55ZC_6TNe*$o*H9?iIYnL7=gqN6)ni-##iTQ0FeSU=D7d+Ap^<CF4^SQ*Zg{K)F'
    'g{QIjR<5%A#lU?Jf$ad>}`ASY!(&cEuHolSrHaO=tzum51ND_c`RO_F4kUe<(@cWSu{iB-iEa!`S{5A+*<4?<JcDs&bb_$h$'
    '`$~QlBDz*$3)L&uqk{5!H61vPn&%-G628K?Y|7x|!xufJJF?q84jVRkW4m1~A9`xlY~|wWXKHZvO8-=51b5GD^I}9pM&5{<F'
    '6BVL=$>p@pB7aO+phMfuf*3twb){Az1b`+QIzP00PjrHt~ecpH8@QVrPq9-u;JFWxKa;bC}izFQ<H%sXTvDR8iK)=hpPYPZO'
    'mSp?OB_|e08x#&QbGYU2$;Y=u5NBjYqAFhRNW@g9Zl=m{3V`ZGx7ydQ*!?|JD-l$;*SlTUX|OUq9j-4{&x%+H`P)pZlgt#y6'
    'BmuByv5IMF(JpNQ~xe6yF;_8!=|Am*We8RuUY|3(9^gu*Jj{uST6Sjp}yZqmnp1~@Zz0!akbx>RL%*;gI6D&)8GP%Bj3E$WR'
    '-jXN`?RDfbfpYd3;IPW8%#PrHsk9-G%gf{Q>>onr9Ol6l9Pfthf=`~D(sODy6QgM10lCuUU@zwOLdgq|sXFl^sAAB5M(c<um'
    'cLSaGa|vI`%;z4UMX$yg=smEZFdtr#ENX4;I<ED@>bpv+lDe?PDIV;Qb{%I1c^wfMOrvx|TT0))LfMB`oJz?^=05KO6+P&L$'
    'GuKJz3pTr<K0ande0jibRH9>U4dT4dFRxU+MrjoAX8_Yc6Ek*UCp7Ibd~-kyW$KJ_ASzu%1~Kw{)Otd`YX78rG9F!FDMcHt+'
    'Yk|K284z%y-?w^MMh)myc$1^vl%Jvv)<Fo_DV82=utqbse7CyI#7`43f3pxV1KFFEr3gmk)fojU~m#Y4nIaRgR^3D_8`wuX4'
    'U2=*jYE3+s<MSxDTq&7%(92|}=vuWYWcII}>}b{ygc`u;|*@m5Q%l*DSRps4w2!C(DK#_n&n`xekEZxL)N%6<Dv0u&R8OI?d'
    'zWg9Q!JXOjr#{n5uw(tFqxR&#Yap5bO?q-XIadCW9w{)x>vAxsH!|cI*w&M)HejZ+7BuL#EzbtBOLup<%tbQC6X@^%t&uMR@'
    'xI1xL7d0_^sx5s21x|@brvQbEZnh)+BYr4{RYj*+w7W0KtBF*XKi#e#GMh_YQ_F5NjP{gc6N|U6BnX8G7JR#&+g%<tIFY^as'
    '03Y)_3<|YU7GEzxbx*JVdzHd9C|$$I#sotdDc&pqig5OIKO~ocI|pJ+eec*T8pELvrg@E@D!dH@ka({t@^fBbX%zN(f(~~ur'
    '^a$^pA?Ix01^iwG9Ppm^=mDMYNq58%-CK@#rbG3-$WTIG=a{dPagVG3Boxbo~t#L^$iS=5XnH^)jY%h0U2Wjx`2oHj5)iW+o'
    'P0?va|GxoFRaKaCEwT|PF(VH+LN$KfkUabFMj;!orJZZed7CH=eSUo!hkZW=FVYgaFpq_fX9&*_~g^7Fl-m@aB?j`O%^;WQg'
    ')v(E5d>gl~*O_G>jH8{HsuB3K=oYCp<3W>hfv(NFz;T7XNyuu~?<M0aB;1uht<^t;X;T6)4Iz)*K6pL`8{TmxHuE$t+XScs<'
    'aE905SoAs2+Eov)u-dfHO60GO^R62lhgVov*dH}G@~**|Jj08TU>r{LRfBUoKsyIwt0qmZq6JKC{ndW{i<Kw|c>4NpMV^VSC'
    '{>YR;soAf-@9L|MDxKqSpUDEgX4N+IDS{ZzFucCUws+pwU|&33B@^KXh^GIreIK%XOw<&gO@L4Oq2%!{uBYH=Ck#r(x#NA%r'
    '1Y|;OH6hjY)wS=gWF;Y;BDrr>{ibB|Je{5gnNYlJ+6VhgYzv%{IH<ha}s*o8zA~IA^oNeRu`&@4pYP*pvF}@QQIBUh%HM>9z'
    '{~IJ`pA;T0neuW*-{cPailyke%qEAHQiSNsp>m7#9'
)
ZAM_HTML = r'''<!doctype html>
<html lang="vi">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover" />
    <meta name="color-scheme" content="light" />
    <title>Zam Rejoin</title>
    <style>
      * {
        box-sizing: border-box;
      }
      html {
        background: #f4f1ea;
      }
      body {
        margin: 0;
        font:
          16px/1.5 system-ui,
          -apple-system,
          Segoe UI,
          sans-serif;
        color: #222720;
      }
      button,
      input,
      select {
        font: inherit;
      }
      button {
        cursor: pointer;
      }
      button:disabled {
        opacity: 0.5;
        cursor: wait;
      }
      button:focus-visible,
      input:focus-visible,
      select:focus-visible,
      a:focus-visible {
        outline: 3px solid #ad521b;
        outline-offset: 3px;
      }
      header {
        background: #212821;
        color: #fcf9ef;
        padding: 16px max(20px, calc((100vw - 1120px) / 2));
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 12px;
      }
      .brand {
        font-size: 19px;
        font-weight: 780;
        display: flex;
        align-items: center;
        gap: 12px;
        letter-spacing: -0.6px;
      }
      .mark {
        background: #ffbd75;
        color: #20251f;
        border-radius: 7px;
        width: 34px;
        height: 34px;
        display: grid;
        place-items: center;
        font: italic 900 27px/1 Georgia;
      }
      .env {
        font:
          12px ui-monospace,
          monospace;
        color: #f3e2c8;
      }
      .env:before {
        content: "";
        display: inline-block;
        background: #f1ad67;
        width: 7px;
        height: 7px;
        border-radius: 50%;
        margin-right: 8px;
      }
      .shell {
        max-width: 1120px;
        margin: 46px auto;
        display: grid;
        grid-template-columns: minmax(185px, 240px) minmax(0, 1fr);
        gap: clamp(24px, 5vw, 84px);
        padding: 0 22px;
      }
      aside {
        border-top: 3px solid #292e26;
        padding-top: 15px;
      }
      aside h2 {
        font-size: 14px;
        margin: 0 0 18px;
      }
      .step {
        display: flex;
        gap: 12px;
        align-items: center;
        color: #666b60;
        padding: 11px 4px;
        border-bottom: 1px solid #d4d4c7;
        font-size: 14px;
      }
      .step i {
        border: 1px solid #a4aa9c;
        width: 17px;
        height: 17px;
        border-radius: 50%;
        display: grid;
        place-items: center;
        font: 11px monospace;
      }
      .step.sel {
        color: #222720;
        font-weight: 720;
      }
      .step.sel i {
        background: #ffbf80;
        border-color: #282d24;
        box-shadow: inset 0 0 0 3px #f6f2e9;
      }
      .step.past i {
        background: #dbe5cf;
      }
      .credit {
        font:
          12px ui-monospace,
          monospace;
        margin-top: 20px;
        color: #5d6559;
      }
      .paper {
        border: 1px solid #c8cabd;
        background: #fffdf7;
        border-radius: 14px;
        overflow: hidden;
        box-shadow: 0 4px 0 #e3e2d6;
      }
      .hero {
        padding: clamp(22px, 4vw, 44px);
        padding-bottom: 20px;
      }
      .eyebrow {
        font:
          700 12px/1.5 ui-monospace,
          monospace;
        letter-spacing: 0.1em;
        color: #845023;
        text-transform: uppercase;
      }
      .hero h1 {
        font-size: clamp(29px, 4.5vw, 48px);
        letter-spacing: -0.055em;
        line-height: 1.08;
        margin: 12px 0;
      }
      .hero p,
      .hint,
      small {
        color: #576153;
      }
      .hero p {
        margin: 0;
        max-width: 62ch;
      }
      .body {
        padding: 0 clamp(20px, 4vw, 44px) clamp(22px, 4vw, 40px);
      }
      .choices,
      .fields,
      .stats {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 12px;
      }
      .choice {
        position: relative;
        text-align: left;
        display: flex;
        flex-direction: column;
        gap: 6px;
        align-items: start;
        border: 1px solid #bec4b6;
        background: #faf9f2;
        border-radius: 10px;
        padding: 19px;
        min-height: 110px;
        color: inherit;
      }
      .choice:hover,
      .choice.on {
        background: #fbedd8;
        border-color: #9d6237;
      }
      .choice b {
        font-size: 21px;
        letter-spacing: -0.04em;
      }
      .choice span {
        font-size: 14px;
        color: #485041;
      }
      .choice .arrow {
        align-self: flex-end;
        line-height: 1;
        color: #854b22;
        font-size: 22px;
      }
      .bar {
        display: flex;
        align-items: center;
        gap: 10px;
        flex-wrap: wrap;
        margin-top: 22px;
      }
      .btn {
        background: #f9f8ef;
        border: 1px solid #b9c0b2;
        color: #293126;
        padding: 10px 16px;
        border-radius: 7px;
        font-weight: 650;
      }
      .primary {
        background: #243023;
        border-color: #243023;
        color: white;
      }
      .danger {
        color: #8b372a;
        background: #fff0e9;
        border-color: #d9af9c;
      }
      [aria-busy="true"] {
        cursor: progress;
      }
      [aria-busy="true"] button {
        pointer-events: none;
        opacity: 0.65;
      }
      .btn:hover {
        filter: brightness(0.95);
      }
      label {
        display: block;
        font-size: 14px;
        font-weight: 650;
        margin: 10px 0;
      }
      input:not([type="checkbox"]),
      select {
        display: block;
        margin-top: 5px;
        width: 100%;
        min-width: 0;
        padding: 10px 12px;
        background: white;
        color: #262d23;
        border: 1px solid #aab5a5;
        border-radius: 6px;
      }
      small {
        display: block;
        font-size: 13px;
        font-weight: 400;
      }
      .pkg,
      .tab {
        padding: 12px 0;
        border-bottom: 1px solid #d6dbd0;
        display: flex;
        align-items: center;
        gap: 10px;
        font-size: 14px;
        overflow-wrap: anywhere;
      }
      .pkg input {
        width: 18px;
        height: 18px;
        accent-color: #345032;
      }
      .pkg code,
      .tab code {
        overflow-wrap: anywhere;
      }
      .hint {
        font-size: 14px;
        margin: 12px 0;
      }
      .msg {
        border-left: 3px solid #be782e;
        background: #fcf1dd;
        padding: 10px 14px;
        margin: 0 0 15px;
        overflow-wrap: anywhere;
      }
      .stats {
        grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
        margin: 12px 0;
      }
      .stat {
        border: 1px solid #cdd3c4;
        border-radius: 6px;
        padding: 11px;
      }
      .stat b {
        display: block;
        font:
          700 23px ui-monospace,
          monospace;
      }
      .stat small {
        margin-bottom: 4px;
      }
      .tab {
        flex-wrap: wrap;
        justify-content: space-between;
      }
      .tag {
        border-radius: 20px;
        background: #ede9db;
        padding: 4px 9px;
        font-size: 12px;
      }
      .tag.ok {
        background: #dbead4;
        color: #244a27;
      }
      .tab .bar {
        margin: 0;
      }
      .mini {
        font-size: 12px;
        padding: 6px 8px;
      }
      .events {
        max-height: 215px;
        overflow: auto;
        margin: 8px 0;
        font:
          13px/1.8 ui-monospace,
          monospace;
        overflow-wrap: anywhere;
      }
      .events time {
        color: #697561;
      }
      .place {
        background: #f1f2e8;
        border: 1px solid #c7cfbc;
        padding: 14px;
        display: flex;
        gap: 14px;
        align-items: center;
        margin: 16px 0;
        border-radius: 8px;
      }
      .place img {
        width: 64px;
        height: 64px;
        border-radius: 7px;
      }
      .num {
        font:
          700 13px ui-monospace,
          monospace;
        color: #825327;
      }
      footer {
        display: flex;
        gap: 18px;
        padding: 18px 0;
        color: #53604f;
        font-size: 13px;
      }
      a {
        color: inherit;
      }
      h3 {
        margin: 21px 0 8px;
        font-size: 16px;
      }
      details {
        margin: 14px 0;
      }
      summary {
        cursor: pointer;
        font-weight: 650;
      }
      .off {
        display: none !important;
      }
      @media (max-width: 720px) {
        .shell {
          display: block;
          margin: 20px auto;
          padding: 0 14px;
        }
        aside {
          border: 0;
          padding: 0;
          margin-bottom: 14px;
        }
        aside h2,
        aside .credit {
          display: none;
        }
        #steps {
          display: flex;
          gap: 4px;
        }
        .step {
          padding: 0;
          border: 0;
          flex: 1;
          font-size: 0;
          height: 5px;
          background: #d3d8ca;
          border-radius: 3px;
        }
        .step i {
          display: none;
        }
        .step.sel {
          background: #aa622e;
        }
        .step.past {
          background: #616f57;
        }
        .hero {
          padding-top: 24px;
        }
        .env {
          font-size: 11px;
        }
      }
      @media (max-width: 420px) {
        .choices,
        .fields {
          grid-template-columns: 1fr;
        }
        .choice {
          min-height: auto;
        }
        .choice .arrow {
          position: absolute;
          right: 15px;
          top: 15px;
        }
        .choice span {
          padding-right: 12px;
        }
        .hero,
        .body {
          padding-left: 16px;
          padding-right: 16px;
        }
        .bar .btn {
          flex-grow: 1;
        }
      }
    </style>
  </head>
  <body>
    <header>
      <div class="brand"><span class="mark" aria-hidden="true">Z</span> Zam Rejoin</div>
      <div id="env" class="env">Local</div>
    </header>
    <div class="shell">
      <aside>
        <h2 id="nav"></h2>
        <div id="steps"></div>
        <div class="credit">zam2109 × anyne</div>
      </aside>
      <main>
        <article class="paper">
          <div class="hero">
            <div class="eyebrow" id="over"></div>
            <h1 id="title"></h1>
            <p id="desc"></p>
          </div>
          <div class="body">
            <div id="msg" class="msg off" role="status"></div>
            <div id="pending" role="status" class="hint off"></div>
            <div id="content"></div>
          </div>
        </article>
        <footer>
          <span>zam2109 × anyne</span
          ><a href="https://discord.gg/EbxdTtEvht" target="_blank" rel="noreferrer">Discord</a
          ><a href="https://zam2109shop.vn/" target="_blank" rel="noreferrer">Shop</a>
        </footer>
      </main>
    </div>
    <script>
      "use strict";
      const $ = (id) => document.getElementById(id),
        esc = (v) =>
          String(v ?? "").replace(
            /[&<>"']/g,
            (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c],
          );
      const token = location.hash.slice(1) || sessionStorage.getItem("zamToken") || "";
      if (location.hash) {
        sessionStorage.setItem("zamToken", token);
        history.replaceState({}, "", "/");
      }
      let lang = sessionStorage.getItem("zamLang") || "vi",
        step = 0,
        advanced = false,
        busy = false,
        snapshot = null,
        filter = "",
        packs = [],
        selected = new Set(),
        place = null,
        placeInput = "2753915549",
        scanDone = false,
        loginOpen = false,
        loginKind = "password",
        verified = false,
        lastError = "",
        timer = null,
        expanded = false;
      const presets = {"2753915549": "Blox Fruits", "4924922222": "Brookhaven RP", "920587237": "Adopt Me!", "113814738390716": "Untitled Upgrade Tree"},
        defaults = {"dpi": 700, "settle": 12, "grace": 75, "poll": 6, "retries": 4, "tile": true},
        opts = { ...defaults };
      const t = (vi, en) => (lang === "vi" ? vi : en);
      const overrides = {};
      const stages = () => [
        t("Ngôn ngữ", "Language"),
        t("Tài khoản", "Account"),
        t("Chế độ", "Mode"),
        t("Ứng dụng", "Apps"),
        "Place",
        t("Theo dõi", "Monitor"),
      ];
      const titles = () => [
        t("Chọn ngôn ngữ", "Choose your language"),
        t("Kết nối Zam Manager?", "Connect to Zam Manager?"),
        t("Bạn muốn chạy thế nào?", "How would you like to run?"),
        t("Xác nhận ứng dụng Roblox", "Confirm your Roblox apps"),
        t("Chọn Place để vào", "Choose a Place"),
        t("Phiên rejoin", "Rejoin session"),
      ];
      const desc = () => [
        t(
          "Chọn ngôn ngữ cho hướng dẫn, cài đặt và trạng thái của từng tab.",
          "Choose the language for setup, settings and tab status.",
        ),
        t(
          "Đăng nhập để kiểm tra tài khoản của bạn. Bạn cũng có thể dùng rejoin ở chế độ khách.",
          "Sign in to verify your account, or continue rejoining as a guest.",
        ),
        t(
          "Cả hai chế độ đều cho bạn xem lại ứng dụng và Place trước khi chạy.",
          "Both modes let you review apps and the Place before launch.",
        ),
        t(
          "Chỉ đánh dấu các bản Roblox bạn muốn mở. Tab sẽ mở theo thứ tự trong danh sách.",
          "Select the Roblox installations to launch. Tabs open in the order shown.",
        ),
        t(
          "Chọn nhanh một game hoặc nhập Place ID. Kiểm tra kết quả trước khi bắt đầu.",
          "Choose a game or enter a Place ID. Review the result before starting.",
        ),
        t(
          "Theo dõi từng tab. Bạn có thể quay lại trang này trong khi tool chạy.",
          "Monitor individual tabs. You can return to this page while the tool runs.",
        ),
      ];
      const messages = {
        idle: ["Sẵn sàng", "Ready"],
        running: ["Đang chạy", "Running"],
        stopping: ["Đang dừng", "Stopping"],
        stopped: ["Đã dừng", "Stopped"],
        queued: ["Chờ đến lượt", "Queued"],
        joining: ["Đang mở game", "Joining"],
        stabilizing: ["Đã kết nối · chờ ổn định", "Connected · settling"],
        online: ["Đã vào game", "In game"],
        hopping: ["Đang chuyển server", "Teleporting"],
        observing: ["Chờ kết nối phục hồi", "Waiting for recovery"],
        cooldown: ["Chờ thử lại", "Retry delay"],
        uncertain: ["Cần xác nhận đã vào game", "Confirm game entry"],
        skipped: ["Bỏ qua tab", "Skipped"],
        attention: ["Cần kiểm tra tab", "Check this tab"],
        launchError: ["Không mở được tab", "Launch failed"],
        tileError: ["ROM chưa xếp được cửa sổ này", "Window placement unavailable on this ROM"],
        probeError: ["Chưa đọc được trạng thái Android", "Android status unavailable"],
        deviceError: [
          "Lệnh Android thất bại. Kiểm tra quyền su của Termux.",
          "Android command failed. Check the root permission for Termux.",
        ],
        rootError: [
          "Cần cấp quyền root cho Termux rồi quét lại.",
          "Grant Termux root access and scan again.",
        ],
        densityError: ["Không xác nhận được DPI của thiết bị.", "Could not verify the device density."],
        restoreError: [
          "Chưa khôi phục được DPI. Mở lại tool sau khi cấp quyền root.",
          "DPI restoration failed. Reopen the tool with root access.",
        ],
        busy: [
          "Phiên đang chạy. Hãy đợi hoặc dừng phiên trước.",
          "A session is active. Wait or stop it first.",
        ],
        selectApps: ["Hãy chọn ít nhất một ứng dụng đã quét.", "Select at least one scanned app."],
        invalidSettings: ["Kiểm tra lại giá trị cài đặt.", "Check the settings and try again."],
        invalidPlace: [
          "Nhập Place ID hợp lệ và kiểm tra lại.",
          "Enter a valid Place ID and check again.",
        ],
        placeUnavailable: [
          "Chưa xác minh được Place. Kiểm tra ID và kết nối Roblox.",
          "Could not verify this Place. Check the ID and Roblox connectivity.",
        ],
        invalidAccount: [
          "Tài khoản hoặc API key chưa được xác thực.",
          "Unable to verify this account or API key.",
        ],
        serviceError: [
          "Không kết nối được dịch vụ. Hãy thử lại.",
          "Service unavailable. Please retry.",
        ],
        noAccess: [
          "Mở liên kết đầy đủ được in trong Termux để điều khiển phiên.",
          "Open the full link printed in the terminal to control this session.",
        ],
        offline: [
          "Mất kết nối với tool local. Kiểm tra cửa sổ terminal.",
          "Local tool disconnected. Check the terminal window.",
        ],
        closed: ["Đã tắt tool. Bạn có thể đóng trang này.", "Tool shut down. You can close this page."],
      };
      const m = (k) => (messages[k] ? t(...messages[k]) : k);
      const btn = (a, label, style = "", attrs = "") =>
        '<button type="button" class="btn ' +
        style +
        '" data-act="' +
        a +
        '" ' +
        attrs +
        ">" +
        esc(label) +
        "</button>";
      const choice = (a, title, note) =>
        '<button class="choice" data-act="' +
        a +
        '"><i class="arrow" aria-hidden="true">↗</i><b>' +
        esc(title) +
        "</b><span>" +
        esc(note) +
        "</span></button>";
      const back = () => btn("back", t("← Quay lại", "← Back"));
      const section = (str) => '<div class="bar">' + str + "</div>";
      const note = (str) => '<p class="hint">' + esc(str) + "</p>";
      const fields = {
        dpi: [
          "DPI thiết bị",
          "Device DPI",
          "Mật độ hiển thị trong phiên. Khi dừng sẽ khôi phục giá trị cũ.",
          "Screen density during the session. Stopping restores the previous value.",
          160,
          960,
        ],
        settle: [
          "Chờ ổn định (giây)",
          "Settle time (sec)",
          "Thời gian kết nối phải ổn định trước khi mở tab kế.",
          "Time to wait after connection before opening the next tab.",
          3,
          90,
        ],
        grace: [
          "Chờ phục hồi (giây)",
          "Recovery window (sec)",
          "Đợi chuyển server hoặc phục hồi kết nối trước khi thử lại.",
          "Time allowed for teleports and recovery before retrying.",
          30,
          300,
        ],
        poll: [
          "Chu kỳ kiểm tra (giây)",
          "Check interval (sec)",
          "Khoảng cách giữa hai vòng kiểm tra.",
          "Time between monitoring passes.",
          2,
          30,
        ],
        retries: [
          "Số lần thử lại mỗi tab",
          "Retries per tab",
          "Khi hết lượt, tool chờ bạn kiểm tra tab.",
          "After the limit the tab waits for your review.",
          1,
          10,
        ],
      };
      function zamSettings() {
        let s = "";
        for (const [k, f] of Object.entries(fields)) {
          s +=
            "<label>" +
            t(f[0], f[1]) +
            '<input data-opt="' +
            k +
            '" type="number" min="' +
            f[4] +
            '" max="' +
            f[5] +
            '" value="' +
            (opts[k] ?? "") +
            '"><small>' +
            t(f[2], f[3]) +
            "</small></label>";
        }
        return (
          '<div class="fields">' +
          s +
          '</div><label class="pkg"><input data-opt="tile" type="checkbox" ' +
          (opts.tile ? "checked" : "") +
          ">" +
          t(
            "Xếp cửa sổ từ trái sang phải (cần ROM hỗ trợ freeform).",
            "Tile windows left to right (requires freeform support).",
          ) +
          "</label>"
        );
      }
      function zamPacks() {
        const list = packs.filter((p) => p.toLowerCase().includes(filter.toLowerCase()));
        return (
          '<div class="num">' +
          t("Tìm thấy", "Found") +
          " " +
          packs.length +
          " · " +
          t("Đang chọn", "Selected") +
          " " +
          selected.size +
          "</div>" +
          list
            .map(
              (p) =>
                '<label class="pkg"><input type="checkbox" data-pkg="' +
                esc(p) +
                '" ' +
                (selected.has(p) ? "checked" : "") +
                "><code>" +
                esc(p) +
                "</code></label>",
            )
            .join("") +
          (!list.length
            ? note(
                scanDone
                  ? t(
                      "Chưa có ứng dụng phù hợp. Hãy kiểm tra bản cài Roblox hoặc đổi từ lọc rồi quét lại.",
                      "No matches. Check the installed Roblox apps or change the filter and rescan.",
                    )
                  : t("Đang chuẩn bị danh sách…", "Preparing the list…"),
              )
            : "")
        );
      }
      function zamOverrides() {
        if (!advanced) return "";
        const rows = [...selected]
          .map((pkg) => {
            const value = overrides[pkg];
            const placeholder = t("Mặc định · Place chung", "Default · shared Place");
            return (
              "<label><code>" +
              esc(pkg) +
              '</code><input inputmode="numeric" maxlength="19" data-custom="' +
              esc(pkg) +
              '" value="' +
              esc(value?.id || "") +
              '" placeholder="' +
              placeholder +
              '"><small>' +
              esc(value?.name || placeholder) +
              "</small></label>"
            );
          })
          .join("");
        return (
          '<details id="overrides"><summary>' +
          t("Place riêng cho từng tab", "Per-tab Places") +
          "</summary>" +
          note(
            t(
              "Để trống để dùng Place chung. Bấm kiểm tra để xác minh tất cả ID.",
              "Leave blank for the shared Place. Check Places to verify all IDs.",
            ),
          ) +
          rows +
          "</details>"
        );
      }
      function zamSetup() {
        if (step === 0)
          return (
            '<div class="choices">' +
            choice("vi", "Tiếng Việt", "Dùng giao diện tiếng Việt") +
            choice("en", "English", "Use the English interface") +
            "</div>"
          );
        if (step === 1) {
          let form = "";
          if (loginOpen) {
            form =
              '<form id="loginForm"><label>' +
              t("Cách xác thực", "Sign-in method") +
              '<select id="method"><option value="password">' +
              t("Tên đăng nhập và mật khẩu", "Username and password") +
              '</option><option value="key" ' +
              (loginKind === "key" ? "selected" : "") +
              ">API key</option></select></label>" +
              (loginKind === "key"
                ? '<label>API key<input id="key" type="password" autocomplete="off" required></label>'
                : "<label>" +
                  t("Tên đăng nhập", "Username") +
                  '<input id="user" autocomplete="username" required></label><label>' +
                  t("Mật khẩu", "Password") +
                  '<input id="pw" type="password" autocomplete="current-password" required></label>') +
              note(
                t(
                  "Thông tin xác thực chỉ gửi đến rejoinmanager.zam2109shop.vn để kiểm tra tài khoản.",
                  "Credentials are sent only to rejoinmanager.zam2109shop.vn for account verification.",
                ),
              ) +
              '<button class="btn primary" type="submit">' +
              t("Xác thực", "Verify account") +
              "</button></form>";
          }
          return (
            form +
            section(
              (!loginOpen ? btn("login", t("Đăng nhập", "Sign in"), "primary") : "") +
                btn("guest", t("Bỏ qua", "Skip")) +
                back(),
            )
          );
        }
        if (step === 2)
          return (
            (verified
              ? note(t("Đã xác thực tài khoản Zam Manager.", "Zam Manager account verified."))
              : "") +
            '<div class="choices">' +
            choice(
              "basic",
              t("Đơn giản", "Simple"),
              t(
                "Chọn ứng dụng và Place. Tool đặt DPI 700, xếp tab và theo dõi rejoin.",
                "Choose apps and a Place. Uses 700 DPI, tiled windows and automatic monitoring.",
              ),
            ) +
            choice(
              "advanced",
              t("Nâng cao", "Advanced"),
              t(
                "Tự chỉnh DPI, xếp cửa sổ, thời gian chờ và giới hạn thử lại của từng tab.",
                "Adjust DPI, tiling, recovery timing and per-tab retry limits.",
              ),
            ) +
            "</div>" +
            section(back())
          );
        if (step === 3)
          return (
            (advanced
              ? "<details " +
                (expanded ? "open" : "") +
                ' id="settings"><summary>' +
                t("Cài đặt nâng cao", "Advanced settings") +
                "</summary>" +
                zamSettings() +
                "</details>"
              : "") +
            "<label>" +
            t("Lọc tên package", "Filter package name") +
            '<input id="filter" value="' +
            esc(filter) +
            '" placeholder="com, vip, anya…" autocomplete="off"></label><div id="packlist">' +
            zamPacks() +
            "</div>" +
            section(
              btn("confirmPacks", t("Xác nhận danh sách", "Confirm selection"), "primary") +
                btn("scan", t("Quét và chọn lại", "Rescan and reselect")) +
                back(),
            )
          );
        if (step === 4) {
          const options = Object.entries(presets)
            .map(
              ([id, n]) =>
                '<option value="' +
                id +
                '" ' +
                (id === placeInput ? "selected" : "") +
                ">" +
                esc(n) +
                "</option>",
            )
            .join("");
          return (
            "<label>" +
            t("Place có sẵn", "Preset Place") +
            '<select id="preset"><option value="">' +
            t("Nhập ID riêng", "Custom Place ID") +
            "</option>" +
            options +
            '</select></label><label>Place ID<input id="placeId" inputmode="numeric" value="' +
            esc(placeInput) +
            '" maxlength="19"></label>' +
            zamOverrides() +
            btn("lookup", t("Kiểm tra Place", "Check Place")) +
            (place
              ? '<div class="place">' +
                (place.image ? '<img alt="" src="' + esc(place.image) + '">' : "") +
                "<div><strong>" +
                esc(place.name) +
                "</strong><small>Place ID " +
                esc(place.id) +
                " · " +
                (place.source === "catalog"
                  ? t("Danh mục cài sẵn", "Built-in catalog")
                  : place.source === "place"
                    ? t("Tên Place từ Roblox", "Place name from Roblox")
                    : t("Tên trải nghiệm từ Roblox", "Experience name from Roblox")) +
                "</small></div></div>"
              : "") +
            note(
              selected.size +
                " " +
                t("tab đã chọn", "selected tabs") +
                " · " +
                (advanced ? opts.dpi : 700) +
                " DPI",
            ) +
            section(
              btn(
                "start",
                t("Bắt đầu rejoin", "Start rejoining"),
                "primary",
                !place ? "disabled" : "",
              ) + back(),
            )
          );
        }
        return zamMonitor();
      }
      function zamMonitor() {
        const s = snapshot;
        if (!s) return "";
        const live = s.phase === "running",
          counter = s.rows.filter((r) => r.launched).length,
          seconds = s.elapsed;
        const stats = [
          [t("Tab đã khởi động", "Tabs launched"), counter + " / " + s.rows.length],
          ["RAM", s.ram === null ? "—" : s.ram + " GiB"],
          ["CPU", s.cpu === null ? "—" : s.cpu + "%"],
          [
            t("Thời gian chạy", "Elapsed"),
            [Math.floor(seconds / 3600), Math.floor(seconds / 60) % 60, seconds % 60]
              .map((n) => String(n).padStart(2, "0"))
              .join(":"),
          ],
        ];
        let html =
          '<div class="num">' +
          m(s.phase) +
          '</div><div class="stats">' +
          stats
            .map((x) => '<div class="stat"><small>' + x[0] + "</small><b>" + x[1] + "</b></div>")
            .join("") +
          "</div>";
        if (s.preview)
          html += note(
            t(
              "Mô phỏng trên PC dùng thời gian rút ngắn. RAM và CPU chỉ đo trên Android.",
              "PC preview uses accelerated timing. RAM and CPU are measured on Android.",
            ),
          );
        html += s.rows
          .map((r, i) => {
            const attr = 'data-target="' + esc(r.pkg) + '"';
            let controls = "";
            if (live) {
              if (["uncertain", "joining", "stabilizing"].includes(r.status))
                controls += btn("confirm", t("Đã thấy vào game", "Confirm in game"), "mini", attr);
              if (["attention", "launchError", "skipped", "uncertain"].includes(r.status))
                controls += btn("retry", t("Thử lại", "Retry"), "mini", attr);
              if (!["online", "skipped", "queued"].includes(r.status))
                controls += btn("skip", t("Bỏ qua tab", "Skip tab"), "mini", attr);
              if (s.preview && r.status === "online")
                controls +=
                  btn("hop", t("Thử hop", "Test hop"), "mini", attr) +
                  btn("dead", t("Thử mất tab", "Test closed tab"), "mini", attr);
            }
            return (
              '<div class="tab"><div><small>Tab ' +
              (i + 1) +
              " · " +
              t("Lượt mở", "Launches") +
              " " +
              r.attempts +
              " · Place " +
              esc(r.place) +
              "</small><code>" +
              esc(r.pkg) +
              '</code></div><span class="tag ' +
              (r.status === "online" ? "ok" : "") +
              '">' +
              m(r.status) +
              "</span>" +
              (controls ? section(controls) : "") +
              "</div>"
            );
          })
          .join("");
        html += section(
          (live ? btn("stop", t("Dừng rejoin", "Stop rejoining"), "danger") : "") +
            (s.phase === "stopped" ? btn("again", t("Thiết lập lại", "New session")) : "") +
            btn("exit", t("Tắt tool", "Shut down tool"), "danger"),
        );
        return (
          html +
          "<h3>" +
          t("Nhật ký phiên", "Session log") +
          '</h3><div class="events">' +
          s.events
            .map(
              (e) =>
                "<div><time>" +
                new Date(e[0] * 1000).toLocaleTimeString(lang) +
                "</time> " +
                esc(m(e[1])) +
                " " +
                esc(e[2]) +
                "</div>",
            )
            .join("") +
          "</div>"
        );
      }
      function zamMsg(key) {
        lastError = key;
        $("msg").textContent = key ? m(key) : "";
        $("msg").classList.toggle("off", !key);
      }
      function zamDraw() {
        document.documentElement.lang = lang;
        $("env").textContent = snapshot?.preview
          ? t("Xem thử trên PC", "PC preview")
          : "Local · Android";
        $("nav").textContent = t("Thiết lập phiên", "Session setup");
        $("steps").innerHTML = stages()
          .map(
            (v, i) =>
              '<div class="step ' +
              (i === step ? "sel" : i < step ? "past" : "") +
              '"><i>' +
              (i < step ? "✓" : "") +
              "</i>" +
              v +
              "</div>",
          )
          .join("");
        $("over").textContent = String(step + 1).padStart(2, "0") + " / 06   ·   " + stages()[step];
        $("title").textContent = titles()[step];
        $("desc").textContent = desc()[step];
        $("content").innerHTML = zamSetup();
        zamMsg(lastError);
      }
      async function zamApi(kind, data = {}) {
        let r;
        try {
          r = await fetch("/api/" + kind, {
            method: "POST",
            headers: { "Content-Type": "application/json", "X-Zam-Session": token },
            body: JSON.stringify(data),
          });
        } catch {
          throw Error("offline");
        }
        let out = await r.json();
        if (!r.ok) throw Error(out.error || "offline");
        return out;
      }
      async function zamScan() {
        packs = (await zamApi("scan")).packages;
        selected = new Set(packs.filter((p) => p.toLowerCase().includes(filter.toLowerCase())));
        scanDone = true;
      }
      function zamValid() {
        return Object.entries(fields).every(
          ([k, f]) => Number.isInteger(opts[k]) && opts[k] >= f[4] && opts[k] <= f[5],
        );
      }
      async function zamDo(a, target) {
        if (busy) return;
        busy = true;
        zamMsg("");
        $("content").setAttribute("aria-busy", "true");
        const waitingFor = {
          lookup: t("Đang tra cứu tên và ảnh trên Roblox…", "Looking up the name and artwork on Roblox…"),
          verify: t("Đang xác thực với Zam Manager…", "Verifying with Zam Manager…"),
          scan: t("Đang quét ứng dụng trên thiết bị…", "Scanning apps on the device…")
        };
        const progressText = waitingFor[a] || (["basic", "advanced"].includes(a) ? waitingFor.scan : "");
        $("pending").textContent = progressText;
        $("pending").classList.toggle("off", !progressText);
        try {
          if (a === "vi" || a === "en") {
            lang = a;
            sessionStorage.setItem("zamLang", lang);
            step = 1;
          } else if (a === "back") {
            step = Math.max(0, step - 1);
          } else if (a === "guest") {
            verified = false;
            step = 2;
          } else if (a === "login") {
            loginOpen = true;
          } else if (a === "verify") {
            const data =
              loginKind === "key"
                ? { key: $("key").value }
                : { username: $("user").value, password: $("pw").value };
            await zamApi("login", data);
            verified = true;
            step = 2;
          } else if (a === "basic" || a === "advanced") {
            advanced = a === "advanced";
            expanded = advanced;
            step = 3;
            scanDone = false;
            packs = [];
            selected.clear();
            zamDraw();
            await zamScan();
          } else if (a === "scan") {
            await zamScan();
          } else if (a === "confirmPacks") {
            if (!selected.size) throw Error("selectApps");
            if (advanced && !zamValid()) throw Error("invalidSettings");
            step = 4;
          } else if (a === "lookup") {
            place = null;
            const shared = await zamApi("place", { id: placeInput.trim() });
            if (advanced) {
              for (const pkg of selected) {
                const value = overrides[pkg];
                if (value?.id) overrides[pkg] = await zamApi("place", { id: value.id });
              }
            }
            place = shared;
          } else if (a === "start") {
            await zamApi("start", {
              packages: packs.filter((p) => selected.has(p)),
              place: place.id,
              overrides: advanced
                ? Object.fromEntries(
                    [...selected].filter((p) => overrides[p]?.id).map((p) => [p, overrides[p].id]),
                  )
                : {},
              options: advanced ? opts : defaults,
            });
            snapshot = await zamApi("status");
            step = 5;
          } else if (a === "stop") {
            await zamApi("stop");
            snapshot = await zamApi("status");
          } else if (a === "exit") {
            if (
              !confirm(
                t("Dừng phiên và tắt tool local?", "Stop the session and shut down the local tool?"),
              )
            )
              return;
            await zamApi("exit");
            clearInterval(timer);
            $("content").innerHTML = "";
            zamMsg("closed");
            return;
          } else if (a === "again") {
            step = 2;
            place = null;
          } else {
            await zamApi("action", { pkg: target, action: a });
            snapshot = await zamApi("status");
          }
          zamDraw();
        } catch (e) {
          zamDraw();
          zamMsg(e.message);
        } finally {
          busy = false;
          $("content").removeAttribute("aria-busy");
          $("pending").classList.add("off");
        }
      }
      document.addEventListener("click", (e) => {
        const b = e.target.closest("[data-act]");
        if (b) zamDo(b.dataset.act, b.dataset.target);
      });
      document.addEventListener("submit", (e) => {
        e.preventDefault();
        zamDo("verify");
      });
      document.addEventListener(
        "toggle",
        (e) => {
          if (e.target.id === "settings") expanded = e.target.open;
        },
        true,
      );
      document.addEventListener("input", (e) => {
        const x = e.target;
        if (x.dataset.custom) {
          overrides[x.dataset.custom] = { id: x.value.trim() };
          place = null;
          document.querySelector(".place")?.remove();
          document.querySelector("[data-act=start]").disabled = true;
          x.nextElementSibling.textContent = x.value
            ? t("Cần kiểm tra ID", "Check this ID")
            : t("Dùng Place chung", "Shared Place");
        }
        if (x.id === "filter") {
          filter = x.value;
          selected = new Set(packs.filter((p) => p.toLowerCase().includes(filter.toLowerCase())));
          $("packlist").innerHTML = zamPacks();
        }
        if (x.dataset.opt) opts[x.dataset.opt] = x.type === "checkbox" ? x.checked : x.valueAsNumber;
        if (x.id === "placeId") {
          placeInput = x.value;
          place = null;
          $("preset").value = presets[placeInput] ? placeInput : "";
          document.querySelector(".place")?.remove();
          document.querySelector("[data-act=start]").disabled = true;
        }
      });
      document.addEventListener("change", (e) => {
        const x = e.target;
        if (x.dataset.pkg) {
          x.checked ? selected.add(x.dataset.pkg) : selected.delete(x.dataset.pkg);
          $("packlist").innerHTML = zamPacks();
        }
        if (x.id === "method") {
          loginKind = x.value;
          zamDraw();
        }
        if (x.id === "preset") {
          placeInput = x.value;
          place = null;
          zamDraw();
          if (placeInput) zamDo("lookup");
        }
      });
      async function zamPoll() {
        if (busy || step !== 5) return;
        try {
          const s = await zamApi("status");
          if (step !== 5 || busy) return;
          snapshot = s;
          $("content").innerHTML = zamMonitor();
          if (lastError === "offline") zamMsg("");
        } catch (e) {
          zamMsg(e.message);
        }
      }
      (async () => {
        zamDraw();
        try {
          snapshot = await zamApi("status");
          if (["running", "stopping", "stopped"].includes(snapshot.phase)) step = 5;
          zamDraw();
        } catch (e) {
          zamMsg(e.message);
        }
        timer = setInterval(zamPoll, 1800);
      })();
    </script>
  </body>
</html>
'''


class ZamError(Exception):
    """A bilingual message key for the UI."""


class ZamNoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def zam_json(url, payload=None, headers=None):
    data = json.dumps(payload).encode() if payload is not None else None
    request = urllib.request.Request(url, data=data, headers={
        "User-Agent": "ZamRejoin/1.0", "Content-Type": "application/json", **(headers or {})})
    try:
        with urllib.request.build_opener(ZamNoRedirect()).open(request, timeout=7) as response:
            return json.loads(response.read(512 * 1024))
    except urllib.error.HTTPError as exc:
        raise ZamError("invalidAccount" if url.startswith(ZAM_MANAGER) and exc.code in (401, 403)
                       else "serviceError") from None
    except (OSError, ValueError):
        raise ZamError("serviceError") from None


def zam_login(data):
    key = data.get("key", "")
    if not key:
        user, password = data.get("username"), data.get("password")
        if not all(isinstance(i, str) and 0 < len(i) <= 512 for i in (user, password)):
            raise ZamError("invalidAccount")
        reply = zam_json(ZAM_MANAGER + "login", {"username": user, "password": password})
        if not isinstance(reply, dict) or reply.get("success") is not True:
            raise ZamError("invalidAccount")
        key = (reply.get("user") or {}).get("api_key")
    if not isinstance(key, str) or not re.fullmatch(r"[!-~]{1,512}", key):
        raise ZamError("invalidAccount")
    reply = zam_json(ZAM_MANAGER + "check_api", headers={"X-API-KEY": key})
    if not isinstance(reply, dict) or reply.get("valid") is not True:
        raise ZamError("invalidAccount")
    return {"verified": True}


def zam_place(place, preview):
    if not isinstance(place, str) or not re.fullmatch(r"[1-9][0-9]{0,18}", place):
        raise ZamError("invalidPlace")
    result = {"id": place, "name": ZAM_PRESETS.get(place, ""), "image": "", "source": "catalog"}
    try:
        universe = int(zam_json(f"https://apis.roblox.com/universes/v1/places/{place}/universe")["universeId"])
        game = zam_json(f"https://games.roblox.com/v1/games?universeIds={universe}")["data"][0]
        result.update(name=str(game["name"])[:160], source="roblox", root=str(game.get("rootPlaceId")))
        if result["root"] != place:
            try:
                asset = zam_json(f"https://economy.roblox.com/v2/assets/{place}/details")
                if asset.get("AssetTypeId") == 9 and asset.get("Name"):
                    result.update(name=str(asset["Name"])[:160], source="place")
            except (ZamError, AttributeError):
                pass
    except (KeyError, IndexError, TypeError, ValueError, ZamError):
        if place in ZAM_PRESETS:
            return result
        raise ZamError("placeUnavailable") from None
    try:
        url = f"https://thumbnails.roblox.com/v1/games/icons?universeIds={universe}&size=150x150&format=Png"
        thumb = zam_json(url)["data"][0]
        if thumb.get("state") == "Completed" and re.fullmatch(r"https://[\w.-]+\.rbxcdn\.com/[^\s]+", thumb["imageUrl"]):
            result["image"] = thumb["imageUrl"]
    except (KeyError, IndexError, TypeError, ZamError):
        pass
    return result


def zam_root(*args, timeout=10, allow_empty=False):
    command = shlex.join(["/system/bin/" + args[0], *map(str, args[1:])])
    try:
        r = subprocess.run(["su", "-c", command], capture_output=True, timeout=timeout,
                           encoding="utf-8", errors="replace")
    except (OSError, subprocess.TimeoutExpired):
        raise ZamError("deviceError") from None
    if r.returncode and not (allow_empty and r.returncode == 1 and not r.stderr.strip()):
        raise ZamError("deviceError")
    return r.stdout


def zam_grid(width, height, count):
    cols = max(1, min(count, round(math.sqrt(count * width / max(height, 1)))))
    rows = math.ceil(count / cols)
    return [(i % cols * width // cols, i // cols * height // rows,
             (i % cols + 1) * width // cols, (i // cols + 1) * height // rows)
            for i in range(count)]


def zam_event(line):
    if re.search(r"(?i)teleport(?:ing|started|::| initiated)|beginTeleport|server hop", line):
        return "hop"
    if re.search(r"(?i)join (?:succeeded|complete)|joined game|fully.?connected|connection accepted from|game_join_loadtime", line):
        return "joined"
    if re.search(r"(?i)(?:error\s*(?:code)?|disconnect(?:ed)?\s*(?:reason|code)?)\s*[:= (]*\b(?:267|268|273|280|600)\b", line):
        return "attention"
    if re.search(r"(?i)(?:error\s*(?:code)?|disconnect(?:ed)?\s*(?:reason|code)?)\s*[:= (]*\b(?:266|277|278|279|285|529|610|769|772|773)\b|connection (?:lost|timed out)", line):
        return "network"
    return ""


def zam_latest_event(lines):
    event = ""
    for line in lines:
        signal_key = zam_event(line)
        if signal_key and not (event == "hop" and signal_key == "network"):
            event = signal_key
    return event


class ZamDevice:
    def __init__(self, preview):
        self.preview = preview
        self.demo = {}
        self.demo_launch = {}
        self.components = {}
        self.density_file = Path.home() / ".zam-rejoin-density"
        self.cpu_prev = None
        self.log_offsets = {}
        self.android_user = "0"

    def zam_scan(self):
        if self.preview:
            return ["com.roblox.client", "com.zam.vip01", "com.zam.vip02"]
        if zam_root("id", "-u", timeout=30).strip() != "0":
            raise ZamError("rootError")
        current_user = zam_root("am", "get-current-user").strip()
        if not current_user.isdecimal():
            raise ZamError("deviceError")
        self.android_user = current_user
        # Ask PackageManager for handlers of the actual launch intent. A substring alone
        # can never add an application. Require Roblox namespace evidence for a clone.
        raw = zam_root("cmd", "package", "query-activities", "--components", "--user", "current",
                       "-a", "android.intent.action.VIEW", "-d", "roblox://placeID=2753915549")
        eligible = {}
        for pkg, activity in re.findall(r"(?m)^\s*([\w.]+)/([\w.$]+)\s*$", raw):
            if not ZAM_PACK.fullmatch(pkg) or pkg in eligible:
                continue
            cls = pkg + activity if activity.startswith(".") else activity
            if pkg != "com.roblox.client" and not cls.startswith("com.roblox.client."):
                dump = zam_root("dumpsys", "package", pkg)
                if not re.search(r"/com\.roblox\.client\.(?:Activity|start\.|Game|Launch|Roblox)", dump):
                    continue
            eligible[pkg] = pkg + "/" + activity
        self.components = eligible
        return sorted(eligible)

    def zam_density(self, dpi):
        if self.preview:
            return
        self.zam_restore()
        current = zam_root("wm", "density")
        if not re.search(r"Physical density:\s*\d+", current):
            raise ZamError("densityError")
        original = re.search(r"Override density:\s*(\d+)", current)
        self.density_file.write_text(original[1] if original else "reset", encoding="ascii")
        zam_root("wm", "density", dpi)
        if not re.search(rf"(?:Override|Physical) density:\s*{dpi}\b", zam_root("wm", "density")):
            raise ZamError("densityError")

    def zam_restore(self):
        if self.preview or not self.density_file.exists():
            return
        old = self.density_file.read_text(encoding="ascii").strip()
        if not re.fullmatch(r"reset|[1-9][0-9]{1,4}", old):
            raise ZamError("densityError")
        zam_root("wm", "density", old)
        self.density_file.unlink()

    def zam_launch(self, pkg, place, tile):
        if self.preview:
            self.demo_launch[pkg] = time.monotonic()
            self.demo[pkg] = ""
            return True
        args = ["am", "start", "--user", "current", "-a", "android.intent.action.VIEW",
                "-d", "roblox://placeID=" + place, "-n", self.components[pkg]]
        self.zam_file_signal(pkg, baseline=True)
        if tile:
            try:
                reply = zam_root(*args[:2], "--windowingMode", "5", *args[2:])
                if not re.search(r"(?i)error|exception|unknown option", reply):
                    return True
            except ZamError:
                pass
        reply = zam_root(*args)
        if re.search(r"(?i)error|exception|unknown option", reply):
            raise ZamError("launchError")
        return False

    def zam_tile(self, pkg, index, total):
        if self.preview:
            return True
        dump = zam_root("dumpsys", "activity", "activities")
        # Only resize a task carrying the exact selected package's activity.
        task = re.search(r"ActivityRecord\{[^\n}]*\s" + re.escape(pkg) + r"/[\w.$]+\s+t(\d+)\b", dump)
        if not task:
            return False
        display = zam_root("dumpsys", "window", "displays")
        size = re.search(r"\bcur=(\d+)x(\d+)", display)
        if not size:
            matches = re.findall(r"size:\s*(\d+)x(\d+)", zam_root("wm", "size"))
            if not matches:
                return False
            width, height = map(int, matches[-1])
        else:
            width, height = map(int, size.groups())
        bounds = zam_grid(width, height, total)[index]
        result = zam_root("am", "task", "resize", task[1], *bounds)
        return not re.search(r"(?i)unknown|exception|error|unsupported", result)

    def zam_file_signal(self, pkg, baseline=False):
        # Inspect only appended bytes of regular logs directly inside this app's log directory.
        # Preserve a per-package offset across polls. Baseline old logs before every launch.
        if pkg not in self.components:
            return ""
        directory = f"/data/user/{self.android_user}/{pkg}/files/logs"
        previous, offset = self.log_offsets.get(pkg, ("-", 0))
        script = r'''
dir=$1
resolved=$(readlink -f "$dir") || exit 0
if [ "$resolved" != "$dir" ]; then
    case "$dir" in
        /data/user/0/*) [ "$resolved" = "/data/data/${dir#/data/user/0/}" ] || exit 0 ;;
        *) exit 0 ;;
    esac
fi
[ -d "$dir" ] || exit 0
newest=""
for file in "$dir"/*.log; do
    [ -f "$file" ] && [ ! -L "$file" ] || continue
    if [ -z "$newest" ] || [ "$file" -nt "$newest" ]; then newest=$file; fi
done
[ -n "$newest" ] || exit 0
meta=$(stat -c '%i %s' "$newest") || exit 0
inode=${meta% *}
size=${meta#* }
printf '%s %s\n' "$inode" "$size"
[ "$4" = "read" ] || exit 0
start=0
if [ "$inode" = "$2" ] && [ "$3" -le "$size" ]; then start=$3; fi
count=$((size - start))
[ "$count" -gt 0 ] || exit 0
[ "$count" -le 16384 ] || count=16384
tail -c "$count" "$newest"
'''
        try:
            raw = zam_root("sh", "-c", script, "zam", directory, previous, offset,
                           "base" if baseline else "read")
        except ZamError:
            return ""
        head, _, body = raw.partition("\n")
        meta = re.fullmatch(r"(\d+) (\d+)", head)
        if not meta:
            return ""
        self.log_offsets[pkg] = (meta[1], int(meta[2]))
        return zam_latest_event(body.splitlines())

    def zam_probe(self, pkg, since):
        if self.preview:
            event = self.demo.pop(pkg, "")
            if event == "dead":
                self.demo_launch.pop(pkg, None)
            if pkg not in self.demo_launch:
                return False, "", since
            if not event and time.monotonic() - self.demo_launch[pkg] > 1:
                event = "joined"
            return True, event, since
        pid = zam_root("pidof", pkg, allow_empty=True).split()
        if not pid:
            return False, "", since
        if not pid[0].isdigit():
            raise ZamError("deviceError")
        file_event = self.zam_file_signal(pkg)
        try:
            raw = zam_root("logcat", "-d", "-t", "300", "-v", "epoch", "--pid=" + pid[0])
        except ZamError:
            return True, file_event, since
        lines, latest = [], since
        for line in raw.splitlines():
            match = re.match(r"^\s*(\d+\.\d+)\s", line)
            if match and float(match[1]) > since:
                latest = max(latest, float(match[1]))
                lines.append(line)
        event = zam_latest_event(lines)
        return True, ("hop" if "hop" in (event, file_event) else event or file_event), latest

    def zam_metrics(self):
        if self.preview:
            return {"cpu": None, "ram": None}
        mem = dict(re.findall(r"(?m)^(\w+):\s*(\d+)", zam_root("cat", "/proc/meminfo")))
        fields = list(map(int, zam_root("head", "-1", "/proc/stat").split()[1:9]))
        total, idle = sum(fields), sum(fields[3:5])
        cpu = None
        if self.cpu_prev and total > self.cpu_prev[0]:
            cpu = round(100 * (1 - (idle - self.cpu_prev[1]) / (total - self.cpu_prev[0])))
        self.cpu_prev = total, idle
        return {"cpu": cpu, "ram": round((int(mem["MemTotal"]) - int(mem["MemAvailable"])) / 1048576, 2)}


class ZamSession:
    def __init__(self, device):
        self.device = device
        self.lock = threading.RLock()
        self.stop = threading.Event()
        self.thread = None
        self.phase = "idle"
        self.rows = {}
        self.events = collections.deque(maxlen=90)
        self.actions = collections.deque()
        self.eligible = []
        self.places = {}
        self.metrics = {"ram": None, "cpu": None}
        self.started = self.ended = 0
        self.options = ZAM_DEFAULT.copy()
        self.place = ""

    def zam_note(self, key, pkg=""):
        with self.lock:
            self.events.appendleft([int(time.time()), key, pkg])

    def zam_change(self, pkg, state):
        with self.lock:
            row = self.rows[pkg]
            if row["status"] != state:
                row.update(status=state, changed=time.monotonic())
                self.zam_note(state, pkg)

    def zam_scan(self):
        with self.lock:
            if self.phase in ("running", "stopping"):
                raise ZamError("busy")
            self.eligible = self.device.zam_scan()
            return self.eligible.copy()

    def zam_start(self, data):
        with self.lock:
            if self.thread and self.thread.is_alive():
                raise ZamError("busy")
            packages = data.get("packages")
            if (not isinstance(packages, list) or not packages or len(packages) > 64
                    or any(not isinstance(p, str) or p not in self.eligible for p in packages)
                    or len(set(packages)) != len(packages)):
                raise ZamError("selectApps")
            if data.get("place") not in self.places:
                raise ZamError("invalidPlace")
            overrides = data.get("overrides", {})
            if (not isinstance(overrides, dict) or any(pkg not in packages or place not in self.places
                                                      for pkg, place in overrides.items())):
                raise ZamError("invalidPlace")
            options = data.get("options", {})
            if not isinstance(options, dict):
                raise ZamError("invalidSettings")
            config = {**ZAM_DEFAULT, **options}
            if any(type(config[k]) is not int or not lo <= config[k] <= hi
                   for k, (lo, hi) in ZAM_LIMITS.items()) or type(config["tile"]) is not bool:
                raise ZamError("invalidSettings")
            self.options, self.place = config, data["place"]
            self.rows = {pkg: {"status": "queued", "attempts": 0, "launched": False,
                               "place": overrides.get(pkg, self.place),
                               "changed": 0, "cursor": 0, "confirm": 0, "protected": 0,
                               "missing": 0, "next": 0, "tilePending": False} for pkg in packages}
            self.started, self.ended = time.monotonic(), 0
            self.events.clear()
            self.actions.clear()
            self.stop.clear()
            self.phase = "running"
            self.thread = threading.Thread(target=self.zam_run, daemon=False)
            self.thread.start()

    def zam_open(self, pkg):
        row = self.rows[pkg]
        with self.lock:
            row["attempts"] += 1
            row.update(cursor=time.time(), confirm=0, protected=0, missing=0, netfault=False)
        try:
            tiled = self.device.zam_launch(pkg, row["place"], self.options["tile"])
            row["tilePending"] = tiled and self.options["tile"]
            if self.options["tile"] and not tiled:
                self.zam_note("tileError", pkg)
        except ZamError:
            self.zam_change(pkg, "launchError")
            return
        with self.lock:
            row["launched"] = True
        self.zam_change(pkg, "joining")

    def zam_observe(self, pkg):
        row, now = self.rows[pkg], time.monotonic()
        grace = 4 if self.device.preview else self.options["grace"]
        settle = 1 if self.device.preview else self.options["settle"]
        status = row["status"]
        if status in ("queued", "skipped", "attention", "launchError"):
            return
        if status == "cooldown":
            if now >= row["next"]:
                self.zam_open(pkg)
            return
        alive, event, row["cursor"] = self.device.zam_probe(pkg, row["cursor"])
        if row["tilePending"] and alive:
            try:
                ok = self.device.zam_tile(pkg, list(self.rows).index(pkg), len(self.rows))
            except ZamError:
                ok = False
            if ok or now - row["changed"] > 8:
                row["tilePending"] = False
                if not ok:
                    self.zam_note("tileError", pkg)
        if event == "hop":
            row.update(protected=now + grace, confirm=0, missing=0, netfault=False)
            self.zam_change(pkg, "hopping")
            return
        if event == "attention":
            self.zam_change(pkg, "attention")
            return
        if alive and event == "joined":
            if not row["confirm"]:
                row["confirm"] = now
            row.update(missing=0, protected=0)
            if status != "online":
                self.zam_change(pkg, "stabilizing")
                status = "stabilizing"
        if now < row["protected"]:
            return
        if status == "hopping" and alive and not event:
            self.zam_change(pkg, "uncertain")
            return
        if not alive or event == "network":
            if not row["missing"]:
                row["missing"] = now
            row["confirm"] = 0
            self.zam_change(pkg, "observing")
        elif status == "observing" and not row.get("netfault"):
            # A process can reappear between samples during a normal teleport.
            row["missing"] = 0
            self.zam_change(pkg, "uncertain")
        if event == "network":
            row["netfault"] = True
        if event in ("joined", "hop"):
            row["netfault"] = False
        if row["missing"] and now - row["missing"] >= grace:
            if row["attempts"] >= self.options["retries"] + 1:
                self.zam_change(pkg, "attention")
            else:
                row["next"] = now + (1 if self.device.preview else min(120, 5 * 2 ** (row["attempts"] - 1)))
                self.zam_change(pkg, "cooldown")
        elif alive and row["confirm"] and now - row["confirm"] >= settle:
            self.zam_change(pkg, "online")
        elif status == "joining" and now - row["changed"] >= grace:
            self.zam_change(pkg, "uncertain")

    def zam_action(self, pkg, action):
        with self.lock:
            if self.phase != "running" or pkg not in self.rows:
                raise ZamError("busy")
            if action not in ("confirm", "skip", "retry", "hop", "dead", "network"):
                raise ZamError("invalidSettings")
            if action in ("hop", "dead", "network") and not self.device.preview:
                raise ZamError("invalidSettings")
            self.actions.append((pkg, action))

    def zam_apply(self):
        with self.lock:
            actions = list(self.actions)
            self.actions.clear()
        for pkg, action in actions:
            row = self.rows[pkg]
            if action == "skip":
                self.zam_change(pkg, "skipped")
            elif action == "confirm" and row["status"] in ("uncertain", "joining", "stabilizing"):
                row.update(confirm=time.monotonic(), missing=0, netfault=False)
                self.zam_change(pkg, "online")
            elif action == "retry" and row["status"] in ("attention", "launchError", "skipped", "uncertain"):
                row.update(attempts=0, netfault=False)
                self.zam_open(pkg)
            elif action in ("hop", "dead", "network"):
                self.device.demo[pkg] = action

    def zam_run(self):
        last_metrics = 0
        try:
            self.device.zam_density(self.options["dpi"])
            while not self.stop.is_set():
                self.zam_apply()
                for pkg in self.rows:
                    if self.stop.is_set():
                        break
                    try:
                        self.zam_observe(pkg)
                    except ZamError:
                        if self.rows[pkg].get("probeOk", True):
                            self.zam_note("probeError", pkg)
                        self.rows[pkg]["probeOk"] = False
                    else:
                        self.rows[pkg]["probeOk"] = True
                if self.stop.is_set():
                    break
                waiting = any(r["status"] in ("joining", "stabilizing", "observing", "uncertain",
                                               "hopping", "cooldown", "launchError", "attention")
                              for r in self.rows.values())
                if not waiting:
                    pkg = next((p for p, r in self.rows.items() if r["status"] == "queued"), None)
                    if pkg:
                        self.zam_open(pkg)
                if time.monotonic() - last_metrics >= 5:
                    try:
                        self.metrics = self.device.zam_metrics()
                    except (ZamError, KeyError, ValueError):
                        self.metrics = {"cpu": None, "ram": None}
                    last_metrics = time.monotonic()
                self.stop.wait(.35 if self.device.preview else self.options["poll"])
        except Exception as exc:
            self.zam_note(str(exc) if isinstance(exc, ZamError) else "deviceError")
        finally:
            try:
                self.device.zam_restore()
            except (ZamError, OSError):
                self.zam_note("restoreError")
            with self.lock:
                self.phase, self.ended = "stopped", time.monotonic()
                self.zam_note("stopped")

    def zam_stop(self):
        with self.lock:
            if self.phase == "running":
                self.phase = "stopping"
            self.stop.set()

    def zam_status(self):
        with self.lock:
            return {"phase": self.phase, "preview": self.device.preview, "place": self.place,
                    "elapsed": int((self.ended or time.monotonic()) - self.started) if self.started else 0,
                    "rows": [{"pkg": p, **{k: r[k] for k in ("status", "attempts", "launched", "place")}}
                             for p, r in self.rows.items()],
                    "events": list(self.events), **self.metrics}


class ZamHTTP(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def zam_send(self, code, body, mime="application/json"):
        raw = (body if isinstance(body, str) else json.dumps(body)).encode()
        self.send_response(code)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src https://*.rbxcdn.com data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.end_headers()
        with contextlib.suppress(BrokenPipeError, ConnectionResetError):
            self.wfile.write(raw)

    def do_GET(self):
        if self.path == "/" and self.headers.get("Host") == self.server.zam_host:
            self.zam_send(200, ZAM_HTML, "text/html")
        else:
            self.zam_send(404, {})

    def do_POST(self):
        host = self.server.zam_host
        if (self.headers.get("Host") != host or self.headers.get("Origin") != "http://" + host
                or not hmac.compare_digest(self.headers.get("X-Zam-Session", "").encode(), self.server.zam_token.encode())):
            self.zam_send(403, {"error": "noAccess"})
            return
        session = self.server.zam_session
        try:
            length = int(self.headers.get("Content-Length", 0))
            if not 0 < length <= 32768:
                raise ZamError("invalidSettings")
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                raise ZamError("invalidSettings")
            result = {}
            if self.path == "/api/status":
                result = session.zam_status()
            elif self.path == "/api/scan":
                result = {"packages": session.zam_scan()}
            elif self.path == "/api/place":
                result = zam_place(data.get("id"), session.device.preview)
                with session.lock:
                    session.places[result["id"]] = result
            elif self.path == "/api/login":
                result = zam_login(data)
            elif self.path == "/api/start":
                session.zam_start(data)
            elif self.path == "/api/action":
                session.zam_action(data.get("pkg"), data.get("action"))
            elif self.path == "/api/stop":
                session.zam_stop()
            elif self.path == "/api/exit":
                session.zam_stop()
                threading.Thread(target=self.server.shutdown, daemon=True).start()
            else:
                self.zam_send(404, {})
                return
            self.zam_send(200, result)
        except ZamError as exc:
            self.zam_send(400, {"error": str(exc)})
        except (ValueError, TypeError, KeyError, AttributeError):
            self.zam_send(400, {"error": "invalidSettings"})
        except OSError:
            self.zam_send(503, {"error": "deviceError"})


def zam_prerequisites(device, report):
    import ssl
    report(20, f"Python {sys.version_info.major}.{sys.version_info.minor} · HTTP / JSON / zlib")
    ssl.create_default_context()
    report(40, "TLS · chứng chỉ HTTPS")
    if device.preview:
        report(70, "PC · chế độ xem thử")
    else:
        if not shutil.which("termux-open-url"):
            report(50, "Đang cài termux-tools…")
            try:
                subprocess.run(["pkg", "install", "-y", "termux-tools"], check=True,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
            except (OSError, subprocess.SubprocessError):
                raise ZamError("Không cài được termux-tools. Chạy pkg install termux-tools rồi mở lại.") from None
        report(65, "Android · đang kiểm tra quyền root")
        try:
            if zam_root("id", "-u", timeout=45).strip() != "0":
                raise ZamError("rootError")
            device.zam_restore()
        except ZamError:
            raise ZamError("Cấp quyền root (su) cho Termux rồi chạy lại. / Grant Termux root and retry.") from None
    report(90, "Bảng điều khiển local · 127.0.0.1")
    report(100, "Hoàn tất kiểm tra và cài đặt")


def zam_splash(device, animate):
    frames = zlib.decompress(base64.b85decode(ZAM_FRAMES)).decode("ascii").split("\n\n")
    log = collections.deque(maxlen=3)
    progress = [0]
    def zam_report(pct, line):
        progress[0] = pct
        log.append(line)
        if not animate:
            print(f"[{pct:3}%] {line}", flush=True)
    if not animate:
        zam_prerequisites(device, zam_report)
        return
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
        job = pool.submit(zam_prerequisites, device, zam_report)
        start, tick = time.monotonic(), 0
        sys.stdout.write("\033[2J\033[H\033[?25l")
        try:
            while True:
                cols, rows = shutil.get_terminal_size()
                width = max(1, min(cols - 2, 78))
                pct = min(progress[0], 18 + tick * 5)
                complete = pct >= 100 and job.done()
                caption = "All Done!" if complete else "Đang check mọi thứ cần thiết để chạy tool..."
                banner = []
                for title, color in [("CẢM ƠN BẠN ĐÃ SỬ DỤNG TOOL CỦA CHÚNG TÔI", "1;93"),
                                     ("Tool được làm bởi: zam2109 và anyne", "1;96"),
                                     ("Tham gia server Discord: https://discord.gg/EbxdTtEvht", "1;95"),
                                     ("Shop chính thức: https://zam2109shop.vn/", "1;92")]:
                    for line in textwrap.wrap(title, width):
                        banner.append((line, color))
                bar = max(1, min(34, width - 9))
                fill = pct * bar // 100
                bottom = [(s, "1;96") for s in textwrap.wrap(caption, width)]
                bottom.append((f"[{'=' * fill}{'-' * (bar - fill)}] {pct}%"[:width], "1;93"))
                inner = max(1, width - 2)
                logs = ["Hoàn tất kiểm tra và cài đặt"] if complete else list(log)[-2:]
                bottom.append(("┌" + "─" * inner + "┐", "90"))
                for item in logs:
                    for line in textwrap.wrap(item, inner):
                        bottom.append(("│" + line.center(inner) + "│", "37"))
                bottom.append(("└" + "─" * inner + "┘", "90"))
                source = frames[tick % len(frames)].splitlines()
                art_height = max(0, min(len(source), rows - len(banner) - len(bottom) - 3))
                art_width = max(1, min(width, int(art_height * 3.25)))
                art = []
                for y in range(art_height):
                    src = source[y * len(source) // art_height]
                    art.append(("".join(src[x * len(src) // art_width] for x in range(art_width)), "97;40"))
                lines = art + banner + [("", "0")] + bottom
                display = [" " * max(0, (cols-len(line))//2) + f"\033[{color}m{line}\033[0m\033[K"
                           for line, color in lines[-max(1, rows-1):]]
                sys.stdout.write("\033[H" + "\n".join(display) + "\033[J")
                sys.stdout.flush()
                if job.done():
                    job.result()
                    if complete and time.monotonic() - start >= 2.1:
                        break
                time.sleep(.10)
                tick += 1
        finally:
            sys.stdout.write("\033[0m\033[?25h\n")
            sys.stdout.flush()


def zam_main():
    parser = argparse.ArgumentParser(description="Zam Rejoin · zam2109 & anyne")
    parser.add_argument("--preview", action="store_true", help="Simulate Android tabs")
    parser.add_argument("--no-browser", action="store_true", help="Print the URL without opening it")
    parser.add_argument("--no-intro", action="store_true", help="Print startup checks without animation")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.stdout.isatty() and not args.no_intro:
        if os.name == "nt":
            os.system("")
        print("\033[2J\033[H", end="", flush=True)
    device = ZamDevice(args.preview or not ZAM_ANDROID)
    # One density owner per Termux user, automatically released on process exit.
    if not device.preview:
        import fcntl
        lock_file = (Path.home() / ".zam-rejoin-lock").open("a")
        try:
            fcntl.flock(lock_file, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            sys.exit("Một phiên Zam Rejoin đang chạy. / Zam Rejoin is already running.")
    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), ZamHTTP) as server:
        server.zam_host = f"127.0.0.1:{server.server_port}"
        server.zam_token = secrets.token_urlsafe(32)
        server.zam_session = ZamSession(device)
        zam_splash(device, sys.stdout.isatty() and not args.no_intro)
        url = f"http://{server.zam_host}/#{server.zam_token}"
        print("Zam Rejoin · zam2109 & anyne\n" + url, flush=True)
        if not args.no_browser:
            try:
                if ZAM_ANDROID:
                    subprocess.Popen(["termux-open-url", url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                else:
                    webbrowser.open(url)
            except (OSError, webbrowser.Error):
                pass  # The printed link works if the user's browser cannot be opened automatically.
        def zam_interrupt(*_):
            raise KeyboardInterrupt
        signal.signal(signal.SIGTERM, zam_interrupt)
        try:
            server.serve_forever(poll_interval=.25)
        except KeyboardInterrupt:
            pass
        finally:
            server.zam_session.zam_stop()
            if server.zam_session.thread:
                server.zam_session.thread.join()


if __name__ == "__main__":
    try:
        zam_main()
    except ZamError as zam_error:
        sys.exit(str(zam_error))
