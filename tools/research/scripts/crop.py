from PIL import Image
src=r'C:\Users\Administrator\.dsh\attachments\v1\objects\e1\e1985d324bd998b177571360fbfaac70615bae17bd605ea257758a5789046f72'
im=Image.open(src); print(im.size)
im.crop((0,0,700,400)).resize((1400,800)).save(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\crop_left.png')
im.crop((600,0,1375,400)).resize((1550,800)).save(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\crop_right.png')
