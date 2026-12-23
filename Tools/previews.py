from PIL import Image
for i in range(1,6): Image.open(f'E:/PogoCat/Tests/shots/preview{i}.png').convert('RGB').resize((800,450),Image.LANCZOS).save(f'E:/PogoCat/PogoCat_Unity/Assets/PogoCat/Textures/Level{i}.png')
