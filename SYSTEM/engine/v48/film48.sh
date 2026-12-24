#!/bin/bash
# real public-domain film (4:3, small) made ready for the video: neutral colour, light denoise, cream frame on its own dark blur. Sources: film/ (see sources-pictures.txt)
cd /home/claude/v48/film
mk(){ ffmpeg -nostdin -v error -y -ss $2 -t $3 -i $1 -an -filter_complex "[0:v]fps=30,crop=iw*.94:ih*.95,hqdn3d=3:3:6:6,$5,split[a][b];[a]scale=1920:-2,crop=1920:1080,gblur=sigma=32,lutyuv=y=val*0.32+8:u=(val-128)*.6+128:v=(val-128)*.6+128[bg];[b]scale=1360:1020:flags=lanczos,unsharp=5:5:.7,drawbox=x=0:y=0:w=iw:h=ih:color=0xE8E2D0@0.9:t=5[f];[bg][f]overlay=(W-w)/2:(H-h)/2" -c:v libx264 -crf 14 -preset fast -pix_fmt yuv420p ../clips/$4.mp4; }
W="colorchannelmixer=rr=.95:gg=1.0:bb=.96,eq=saturation=.7:contrast=1.14:gamma=.95"; L="colorchannelmixer=rr=.96:gg=.99:bb=1.0,eq=saturation=.4:contrast=1.5:gamma=.8"; B="hue=s=0,eq=gamma=.72:contrast=1.08"
mk vienna.ogv 210.05 4 film_khr "$W" & mk vienna.ogv 112.35 3 film_shake "crop=iw*.78:ih*.78:0:ih*.12,$W" & mk vienna.ogv 250.1 3.8 film_london "$L" & mk cuba.ogg 57.1 3.2 film_fleet "$B" & mk cuba.ogg 50.35 3 film_ships "$B" & wait
