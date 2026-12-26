import sys;from PIL import Image
p,out=sys.argv[1:3];W=Image.new('RGB',(2000,1280))
for i,n in enumerate(('avant','arriere','cote','dedans')):W.paste(Image.open(f'{p}_{n}.png').convert('RGB'),(1000*(i%2),640*(i//2)))
W.save(out)
