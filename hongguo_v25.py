# SPDX-License-Identifier: GPL-3.0-only
# 本版本含 GPL 移植代码；来源见同目录第三方说明.md，许可见 LICENSE-GPL-3.0.txt。
# 来源：https://github.com/ch6vip/fqapp 与 https://github.com/tsukiyo-zero/hongguoTV
# 2026-11-11：移植 Argus551/Ladon，绑定真实匿名身份，适配影视仓单文件插件。
# 2026-11-17：参考 N3urda/hongguoTV、tsukiyo-zero/hongguoTV 移植 v5 播放协议，保留 drpys 来源。
# 2026-11-22：参考 aston314/hongguo-tv 0b4a623 的同身份主备域和 v5 GET 恢复。
# 按 GPL-3.0-only 发布此合并源码；不提供适销性或特定用途适用性的保证。
"""影视仓红果插件：网络和播放处理都在电视本机运行。"""

import base64
import bisect
import gzip
import hashlib
import html
import io
import json
import os
import re
import secrets
import struct
import threading
import time
import uuid
import unicodedata
from contextlib import nullcontext
from email.utils import parsedate_to_datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qsl, quote, urlencode, urlparse

import requests
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
"""2026-12-13 核验的完结剧目录备份，仅含编号、核验时间和官网版本摘要。"""
STARTER_CATALOG = {
    '7712033187060255768': (1797158013, 'd2c8fe2d479f9d7f74c12598f9ac2eaa77028fd5ecc1f3684c35e7ed33ff60a7', (
        '7712033193213299736', '7712033192923892760', '7712033192877771800', '7712033193108442136',
        '7712033192957447192', '7712033194383526937', '7712033194928770072', '7712033194769386558',
        '7712033194819718168', '7712033195457268761', '7712033196182866968', '7712033196614880280',
        '7712033196799446041', '7712033198959496216', '7712033197625723929', '7712033197835422744',
        '7712033200708520984', '7712033198623951896', '7712033200335227928', '7712033200859532312',
        '7712033200444296216', '7712033200922430488', '7712033202608557080', '7712033202314939416',
        '7712033202449173566', '7712033202663083032', '7712033202981850136', '7712033204084952088',
        '7712033204131073048', '7712033206303738904', '7712033206114995224', '7712033206215642136',
        '7712033205867531288', '7712033206148533272', '7712033207708814360', '7712033207947889688',
        '7712033212289010712', '7712033208430251032', '7712033208493165592', '7712033209415896088',
        '7712033210191858712', '7712033211018136600', '7712033210741312537', '7712033211068451864',
        '7712033212628749336', '7712033212754578457', '7712033213236907032', '7712033213698296856',
        '7712033215287938072', '7712033214293888024', '7712033214323248152', '7712033215636065304',
        '7712033215615077400', '7712033215929650200', '7712033216013552664', '7712033217003408408',
        '7712033218312014872', '7712033218182007832', '7712033217682869272', '7712033218723073048',
        '7712033218790165566', '7712033219687746584', '7712033220027485246', '7712033220253994046',
        '7712033220627287064', '7712033220623076376', '7712033221424188440', '7712033221759749144',
        '7712033222015601688', '7712033222313397272', '7712033222288231448', '7712033223101926424',
        '7712033223647169560', '7712033223869484056', '7712033223961758744', '7712033224020462616',
        '7712033224712539198', '7712033229020072984', '7712033225450736664', '7712033225777892376',
        '7712033227099081790', '7712033227031989310', '7712033227635952664', '7712033227682090008',
        '7712033228780997657', '7712033230420970520', '7712033229334662168', '7712033230483885080',
        '7712033230630702104', '7712033230983007256', '7712033231280819262', '7712033232962735128',
        '7712033232262269977', '7712033232551676952', '7712033233075981336', '7712033232945957912',
        '7712033233877093400', '7712033234560764952', '7712033234770480152', '7712033234619485208',
        '7712033235387026456', '7712033235961646104', '7712033236842466366', '7712033237559675929',
        '7712033236930530328', '7712033237828127806', '7712033238188837912', '7712033239585524760',
        '7712033238797011992', '7712033239459712024',
    )),
    '7717114600717569048': (1797158011, '233796a4e5377afdf932c51bd043e4dd6e6940e88a38e6ac05a10361c5bb306e', (
        '7717114606597966873', '7717114608783248409', '7717114608120499225', '7717114606967082046',
        '7717114606442777625', '7717114608783215641', '7717114608657370137', '7717114612235111448',
        '7717114610423188505', '7717114612100910105', '7717114610523835417', '7717114612071533593',
        '7717114612168002585', '7717114613262732313', '7717114614764276761', '7717114614302919705',
        '7717114614269348889', '7717114614311308313', '7717114615426993214', '7717114616282614809',
        '7717114616160979993', '7717114617926798361', '7717114616689462297', '7717114617775803417',
        '7717114617914215449', '7717114618555927577', '7717114623211621401', '7717114619503840281',
        '7717114621026372633', '7717114619948436505', '7717114622049799193', '7717114621173189657',
        '7717114621827484697', '7717114623031249945', '7717114625203899417', '7717114625363283006',
        '7717114624222448664', '7717114627439479833', '7717114625120029720', '7717114626550271001',
        '7717114627850521625', '7717114626852277273', '7717114627070381081', '7717114630161583129',
        '7717114629020716057', '7717114629490478105', '7717114632577502233', '7717114629872159769',
        '7717114630807489561', '7717114631302417433', '7717114631772179481', '7717114631881247769',
        '7717114632799783960', '7717114634452339737', '7717114634276195353', '7717114634326510617',
        '7717114634490088473', '7717114634515270681', '7717114635886808088', '7717114636083940414',
        '7717114636302027801', '7717114636377525273', '7717114636826315800', '7717114637828770840',
        '7717114638311115801', '7717114638025903129', '7717114638428539929', '7717114638990593049',
        '7717114639540030489', '7717114640328576025', '7717114640555068441', '7717114640475360281',
        '7717114641012231193', '7717114641393912857', '7717114642316659737', '7717114642366991385',
        '7717114642966776857', '7717114642895490073', '7717114644044712985', '7717114644204112921',
        '7717114645307198488', '7717114645797948441', '7717114648096410648', '7717114645978287129',
        '7717114645953121305', '7717114647081405465', '7717114648113204249', '7717114647974792217',
        '7717114647890906137', '7717114648759127065', '7717114650566855704', '7717114649782520856',
        '7717114650076122137', '7717114649996446745', '7717114650554289177', '7717114652492057625',
        '7717114651644808217', '7717114651766443033', '7717114652341046297', '7717114652374600729',
        '7717114653830040600', '7717114653439953945', '7717114655180606489', '7717114654245260350',
        '7717114654941531161', '7717114656241765401',
    )),
    '7717144511784176702': (1797158015, '1fc53c6c86d31d2d20ccc09bf711f597d96cae1da7f4aa00f750aa8b7b5e295e', (
        '7717144519816252440', '7717144519916932121', '7717144519929498649', '7717264582342954046',
        '7717264582342872126', '7717264582342904894', '7717264582342921278', '7717264582342888510',
        '7717264589624183870', '7717264589620005912', '7717264589624200254', '7717264589620005950',
        '7717264589619989566', '7717264595236211774', '7717264595236244542', '7717264595236162622',
        '7717264595236179006', '7717264595236195390', '7717264601838013502', '7717264601838046270',
        '7717264601842207768', '7717264601838079038', '7717264601837997118', '7717267695300774936',
        '7717267703014116414', '7717264608632785982', '7717264608632769598', '7717264608628575294',
        '7717277481031470142', '7717277481031437374', '7717277481035631678', '7717277481039842328',
        '7717277481031453720', '7717277487557823550', '7717277487557790782', '7717277487557856318',
        '7717277487557774398', '7717277487561985086', '7717277492842646590', '7717277492842613822',
        '7717286177241336894', '7717286177241320510', '7717286177241369662', '7717286177241353278',
        '7717286177241304126', '7717286182832311358', '7717286182836522046', '7717286182836505625',
        '7717286182832344126', '7717286182832327742', '7717286187756440638', '7717286187760618558',
        '7717286187764812862', '7717286187794172953', '7717286187789978686', '7717286192772893758',
        '7717286192764423230', '7717286192768633918', '7717286192772860990', '7717286192772828222',
        '7717286197956987966', '7717286197961182270', '7717286197969554494', '7717286197969570878',
        '7717286197956971582', '7717286202474236990', '7717292652944690238', '7717292652940495934',
        '7717292652944706584', '7717292652944723006', '7717292652944706622', '7717292657650748478',
        '7717292657650699326', '7717292657650764862', '7717292657650732094', '7717292657650715710',
        '7717292662188969022', '7717292662188985406', '7717292662188952638', '7717292662188936254',
        '7717292662188936216', '7717292666211290174', '7717292666211339326', '7717292666211306558',
        '7717292666215484478', '7717292666211273790', '7717292670304930878', '7717292670304914494',
        '7717292670304996414', '7717292670304963646', '7717292670304914457', '7717292676176940057',
        '7717292676172811326', '7717292676172778558', '7717292676172844094', '7717292676172745790',
        '7717292680471907352', '7717292680467745854', '7717292680467729470', '7717292680467729432',
        '7717292680467713086', '7717292684599135294', '7717292684599118910', '7717292684599102526',
        '7717292684599118872', '7717292684594924606', '7717292688663383064', '7717292688659237950',
        '7717292688663399448', '7717292688659205182', '7717292688659205145', '7717292693826571326',
        '7717292693830782014', '7717292693830814745', '7717292693826587710', '7717292693830781977',
        '7717296525151341630', '7717296525151358014', '7717296525151325246', '7717296525151308862',
        '7717296525151390782', '7717296531195300926', '7717296531195317310', '7717296531195300889',
        '7717296531195350078', '7717296531191123006', '7717296536886971454', '7717296536886987838',
        '7717296536887020606', '7717296536882809918', '7717296536882777150', '7717296542285073470',
        '7717296542285040702', '7717296542285057049', '7717296542289251353', '7717296542289251390',
        '7717296546999438398', '7717296547003681854', '7717296547003649086', '7717296547003960382',
        '7717296546999471166', '7717296553395751998', '7717296553391574078', '7717296553391557694',
        '7717296553391623230', '7717296553391590462', '7717296561490775102', '7717296561490873406',
        '7717296561490758718', '7717296561490807870', '7717296561490840638', '7717296566079327294',
        '7717296566075132990', '7717296566075149374', '7717296566075182142', '7717296566075165758',
        '7717296570814778430', '7717296570814712894', '7717296570814696510', '7717296570814729278',
        '7717296570814745662', '7717296577525615678', '7717296577525582873', '7717296577525648446',
        '7717296577525599294', '7717296577525582910', '7717299056938077246', '7717299056938060862',
        '7717299056938093630', '7717299056938126398', '7717299056938060824', '7717299061673430078',
        '7717299061677739070', '7717299061677673534', '7717299061677706302', '7717299061677640766',
        '7717299066941508670', '7717299066941541438', '7717299066941492286', '7717299066941574206',
        '7717299066941475902', '7717299071643356222', '7717299071643323454', '7717299071643290686',
        '7717299071643307070', '7717299071643290648', '7717299076760423486', '7717299076760390718',
        '7717299076760374334', '7717299076760357950', '7717299076760341566', '7717299080925301822',
        '7717299080921091134', '7717299080921123902', '7717299080921140286', '7717299080921107518',
        '7717299085442567193', '7717299085438372926', '7717299085438389310', '7717299085438356542',
    )),
}

"""播放请求签名的纯 Python 实现；打包时内嵌，电视无需额外运行环境。"""
import base64
import hashlib
import re
import secrets
import struct
from urllib.parse import urlencode

"""公开协议置换表，非用户密钥；来源固定提交 7d5e4b8124c5。"""

SG_SBOX = bytes.fromhex(
    "fa7d086b9c59b34b045f39d0384a91990067a6209ff54d827326eedf18668333800319fbd9feaeaaa9b052c60bf379254e78b436ac5d1a279e88dbbd3c63ec49"
    "15c1301fdcb856d46ccdca0943c835a3ef1ef496d2fc0e727b9484d1ea455a62023fd31281342bdd7ee628f2a54613013b21f66137292a0ded8cafbf9d5cbb24"
    "760f75e45389e1988db19a65704f544c58ab6e6f8b23c407110cbacfa0a48ed8053d14b2da74c3d7e7bed67fde48163e8590a155b7774222c986502e17f96431"
    "2c9bf16d1c4468e3e9a89397cb3257ebe5716aadc0ccc7c5fd601da22d47a7e251695e7ace0a41b6958ff7b987e03a06108ab5f85bd5f0bc92ff7c2fc2e81b40"
    "ec1bdabdba98910cb22b83413467fb0ad876b546055961237590872ae350154cacb179ebaee595470468f0863d518b0fca8ee4b94ef21282bc0ed5f7ef2825cf"
    "5b5de96a5502e133be93e7f5ad9d3e3924a8e2fa1757d07a0d0830d6b8a38dfd079ac41e6e226497d21db0bf45663f6cdddb2780a711dca6c552f8c0b6c85c00"
    "73607ba01913aac935484bd3a4cd9f99f3104440547e29f4061fa2aba12f3cf6af856236217f5edf201ab3b4e6ff72848f6526945a77ea4378c74acc2c146bc6"
    "e87453fcd41cce317003188c96383289f13a5fd7f9a969b7633758c23bc371cb9e92018a0b4d889bbb4f6d6fe0fea549de561609ed9cc12dee817dd97cd12e42"
    "5b4dc1a65dea44fd454e1ba13fd189e17d2faadbabad59cbb1ce9a28c9e0f670394ad7ff30f5ddbc573b118db2ee00b6e61a5a7cf9dec4cd2e80bbb94ca59f84"
    "08c66f426cf027e78b3a9c51fb6721754131a7ca20432ab7bfd97af2b5f88c2c23834f8f60a004133714e301c563665c7481df58bd68903dd2b334f419933229"
    "d649ae0d4bd8079eac1e2d0b40b872ba761071a8e4561d48fee5c24791da87269d1f886bc098be25099733a385165e7fdc6e54e9f7a9c8e8c377d0822bec0262"
    "8a920e3eb00f05f3f19678388636183c24cf0ab453cc6165a4c794d5157e6def792235126a8e5206557b46645095e20cedd31703a29b99eb1cfcafd47369fa5f"
    "f72c1ebfc8e1f39f76807148aa94ad64fb89c660c332b34dd2e044dd5fa8b1c7682334c96d127fb7eb15bea9d17893a00c92a4d747e38ac270ab26419a79a7d8"
    "14858fc06f56d08c11b92e3ce29dcf0ede035d463ecd38430f335ad91a656c223bfc30a688ea37a2b48d8e519cd640eef9f884f4ae97e9ca0a456757042f835c"
    "d5c5c482b6a391981f4aac96816ecb1b0908af1895497d54edfa16313adab866f5a5f1fe10010674cc63df7c2825f6ceb24f8be5bc8769bb8621070036e70b50"
    "599b1ce862581961f2bd275eba1de699423d0d2ab5dc5b29f02d4c537b6a734e3f75ff4ba1351755723920d3b0fdef02ec777ee42bdb90c1059e7ad4526b2413"
)
SG_ORDERS = bytes.fromhex(
    "0f0704000908030a060b050d0e010c020f05080c0009020103070e060b0a0d04060500070c000a04080f010b0d09020e060b02050403080101070a000d0c090e"
    "0d070e0f0b0208030c0509010004060a0d0902060f0b0a040807000c0503010e0c090f07060f030e020d0405010b0a000c050a090e0802040407030f01060b00"
    "0b0f0408020a0700090d06010e03050c0b060a0508020c03070f0e090d0001040906080f050800040a0b030d01020c0e090d0c0604070a03030f00080105020e"
    "01000d0f090a0b0e0402080703060c0501080a0c0f0905060b000304020e070d04080f000c0f0e0d0a01060207090503040205080d0b0a0606000e0f070c0903"
    "0a08040f000b01060d0c0709030e05020a070b050f00020e0108030d0c0609040d070f08050f06040b0a0e0c090002030d0c020704010b0e0e08060f09050003"
)
SG_MD5C = (
    0xa7aefe20, 0x7149f1d6, 0x47e4ca07, 0xe9b58f67, 0x93b924de, 0xc614d0f5, 0x38afe0ef, 0xb2bbad73,
    0xe24444c3, 0x9d3aec9b, 0xdf7b37e4, 0xd8b16d40, 0xf8ac31b8, 0x76b9a90b, 0x31d833ee, 0x953fce64,
    0x353595a4, 0x4609c13b, 0x36925008, 0x8c6d0925, 0x5df5c177, 0x1cfbf52b, 0x8a4fa7f0, 0x114ca35e,
    0x8193f984, 0x7a7a8733, 0x316ab4d5, 0x3c20cfc9, 0xa6d84453, 0x3a18500c, 0x798ec47a, 0x97a76b28,
    0x66c4ff96, 0x51716443, 0x0dd2fc3b, 0xb5696da7, 0xbbeb3ac5, 0x5c53d204, 0xd32608ce, 0x7279b9ec,
    0xf4188ecf, 0xf7d793db, 0x332cc491, 0xab76ae15, 0x9bebe727, 0x18a01384, 0x5be9f8a7, 0x5f90a754,
    0x39b663c0, 0x36673c83, 0x7c92f514, 0x9d7d94d7, 0xe2e8d9aa, 0x5f7e9ea9, 0x7abd4551, 0x569e05da,
    0x40a25632, 0x3df5a9a5, 0xbab37d80, 0x454286dc, 0x3f5d4e78, 0x03d7b75d, 0xb1fe4af7, 0xa5ab26a3,
)



def sg_rot(value, count, width=32):
    mask = (1 << width) - 1
    value &= mask
    count %= width
    return ((value << count) | (value >> ((width - count) % width))) & mask


def sg_le(value):
    return struct.pack("<I", value & 0xffffffff)


def sg_sm3(data):
    # 部分电视的 OpenSSL 未包含 SM3，使用标准算法确保 Python 3.8 可运行。
    length = len(data) * 8
    padded = data + b"\x80"
    padded += b"\0" * ((56 - len(padded)) % 64) + struct.pack(">Q", length)
    state = [0x7380166f, 0x4914b2b9, 0x172442d7, 0xda8a0600, 0xa96f30bc, 0x163138aa, 0xe38dee4d, 0xb0fb0e4e]
    for offset in range(0, len(padded), 64):
        words = list(struct.unpack_from(">16I", padded, offset))
        for index in range(16, 68):
            value = words[index - 16] ^ words[index - 9] ^ sg_rot(words[index - 3], 15)
            words.append(value ^ sg_rot(value, 15) ^ sg_rot(value, 23) ^ sg_rot(words[index - 13], 7) ^ words[index - 6])
        a, b, c, d, e, f, g, h = state
        for index in range(64):
            constant = 0x79cc4519 if index < 16 else 0x7a879d8a
            first = a ^ b ^ c if index < 16 else (a & b) | (a & c) | (b & c)
            second = e ^ f ^ g if index < 16 else (e & f) | (~e & g)
            rotate = sg_rot(sg_rot(a, 12) + e + sg_rot(constant, index), 7)
            next_a = (first + d + (rotate ^ sg_rot(a, 12)) + (words[index] ^ words[index + 4])) & 0xffffffff
            next_e = (second + h + rotate + words[index]) & 0xffffffff
            a, b, c, d = next_a, a, sg_rot(b, 9), c
            e, f, g, h = next_e ^ sg_rot(next_e, 9) ^ sg_rot(next_e, 17), e, sg_rot(f, 19), g
        state = [left ^ right for left, right in zip(state, (a, b, c, d, e, f, g, h))]
    return struct.pack(">8I", *state)


def sg_branch(query, body, stamp):
    digest = sg_sm3(query.encode())
    body_digest = hashlib.md5(body).digest() if body else bytes(16)
    value = 0x20230928
    for part in (digest, body_digest, sg_le(stamp)):
        for index, byte in enumerate(part):
            value = ((value >> 4) ^ value ^ (value << 6) ^ byte) if index % 2 == 0 else ~((value >> 7) ^ value ^ (byte | (value << 12)))
            value &= 0xffffffff
    return value, digest, body_digest


def sg_f13(iv, stamp, digest, body_digest):
    group = ((iv & 15) - 2) // 3
    count = ((0x8980f29b, 0xeb549c7f, 0xb08726db, 0xd40cb5e6, 0xe8f559e4)[group] + stamp) & 0xffffffff
    shift = (count + 5) & 7
    message = digest + body_digest + sg_le(stamp) + bytes(((byte * 257) >> shift) & 255 for byte in bytes.fromhex("8496779dd4150bf8")) + bytes([160, 1, 0, 0])
    start = [sg_rot(value, -(count & 31)) for value in (0x79e0f2fb, 0xc8b52570, 0xebc2f8cd, 0x7c104d93)]
    end = [sg_rot(value, -((count + 6) & 31)) for value in (0x19be4866, 0xe85986b4, 0xe19b326e, 0x71d1d7d4)]
    shifts = ((7, 12, 17, 22), (5, 9, 14, 20), (4, 11, 16, 23), (6, 10, 15, 21))
    a, b, c, d = start
    for index in range(64):
        part = index // 16
        value = ((b & c) | (~b & d), (b & d) | (c & ~d), b ^ c ^ d, c ^ (b | ~d))[part]
        word = struct.unpack_from("<I", message, SG_ORDERS[group * 64 + index] * 4)[0]
        next_b = (b + sg_rot(a + value + word + sg_rot(SG_MD5C[index], -((count + 1) & 31)), shifts[part][index % 4])) & 0xffffffff
        a, b, c, d = d, next_b, b, c
    result = b"".join(sg_le((left + value) ^ right) for left, value, right in zip(start, (a, b, c, d), end))
    check = 0x20220420
    for index, byte in enumerate(result[:12]):
        check = ((check >> 3) ^ check ^ byte ^ (check << 7)) if index % 2 == 0 else ((check >> 5) ^ check ^ ~(byte | (check << 11)))
        check &= 0xffffffff
    return result + sg_le((check | 4) ^ 0x1000000)


class SignProto:
    """只编码签名用到的 protobuf 字段，避免在电视引入大型依赖。"""
    def __init__(self):
        self.data = bytearray()

    def varint(self, value):
        while value > 127:
            self.data.append((value & 127) | 128)
            value >>= 7
        self.data.append(value)

    def integer(self, field, value):
        self.varint(field << 3)
        self.varint(-value * 2 - 1 if value < 0 else value * 2)

    def blob(self, field, value):
        if isinstance(value, str):
            value = value.encode()
        self.varint((field << 3) | 2)
        self.varint(len(value))
        self.data.extend(value)

    def floating(self, field, value):
        self.varint((field << 3) | 5)
        self.data.extend(struct.pack("<f", value))


def sg_proto(query, stamp, nonce, device_id, digest, body_digest, f13, version):
    device, report, environment, count, output = [SignProto() for unused in range(5)]
    for field, value in ((1, 1), (2, 2), (7, -888888), (8, -888888), (9, 3), (10, -888888), (14, 4), (23, 41), (24, 36), (29, -1), (38, 31)):
        device.integer(field, value)
    for field, value in ((3, "8662"), (4, device_id), (5, "Ai6svO3PyrwDOUSmO6ZcResxu"), (6, "!noperm!"), (11, "!notset!"), (12, "Asia/Shanghai,8"), (13, "zh_CN"), (22, "16")):
        device.blob(field, value)
    for field, value in enumerate((255.24993896484375, 35.58599090576172, 3.467449188232422, 3.467449188232422, 255.1754913330078, 42.17544174194336), 16):
        device.floating(field, value)
    for field in range(25, 29):
        device.integer(field, 1728388016635 + (2 if field == 28 else 0))
    for field, value in enumerate(("25053RT47C", "Redmi", "25053RT47C", "25053RT47C", "Redmi", "Redmi", "Redmi"), 30):
        device.blob(field, value)
    # 签名需保持参考协议的字段序列；统一按字段编号重新排列。
    device.data = bytearray(sg_order_proto(device.data))
    for field, value in ((1, stamp), (2, -2), (4, 200)):
        report.integer(field, value)
    for field, value in ((1, 110), (2, 146331399), (3, 146331396), (5, 7)):
        environment.integer(field, value)
    environment.blob(6, "v04.06.04.03-bugfix")
    environment.integer(7, 11001)
    environment.blob(12, device.data)
    environment.blob(13, report.data)
    environment.blob(14, version)
    for field, value in ((1, 111), (2, 10), (3, 694367), (5, 586952199)):
        count.integer(field, value)
    # 下列是公开协议常量，不是账号令牌或用户密钥。
    output.blob(1, bytes.fromhex("f7e85ffad7d7dc3bd62ac87057cf6118"))
    output.integer(2, 3)
    output.integer(3, nonce)
    for field, value in ((4, "8662"), (5, device_id), (6, "1588093228"), (7, version), (8, "v04.06.04-ml-android")):
        output.blob(field, value)
    output.integer(9, 67503104)
    output.blob(10, bytes.fromhex("4001000000000000"))
    output.integer(12, stamp)
    for field, value in ((13, f13), (14, digest[:6]), (15, count.data), (16, "AXYQOS6n2m60x1fVZHIrH3iol")):
        output.blob(field, value)
    output.integer(17, stamp)
    output.blob(19, sg_sm3(query.encode() + body_digest + b"none"))
    output.blob(20, "none")
    output.integer(21, 312)
    output.blob(23, environment.data)
    output.blob(24, '{"cmr":16777216,"cmr2":16777216,"un_h":1879194040,"vpn":0,"kd":0,"fkd":3672518972,"pd":-1872573247,"dyn":"","do":0,"tk":true}')
    return bytes(output.data)


def sg_order_proto(data):
    # 仅处理内部生成且长度已知的数据，不解析来自网络的 protobuf。
    position, fields = 0, []
    def read_varint():
        nonlocal position
        value, shift = 0, 0
        while True:
            byte = data[position]
            position += 1
            value |= (byte & 127) << shift
            if byte < 128:
                return value
            shift += 7
    while position < len(data):
        start = position
        tag = read_varint()
        if tag & 7 == 0:
            read_varint()
        elif tag & 7 == 2:
            size = read_varint()
            position += size
        else:
            position += 4
        fields.append((tag >> 3, bytes(data[start:position])))
    return b"".join(value for field, value in sorted(fields))


def sg_helios(stamp, nonce, license_id="1588093228"):
    mask = (1 << 64) - 1
    words = struct.unpack("<4Q", hashlib.md5(sg_le(nonce) + b"8662").hexdigest().encode())
    key, pending = words[0], list(words[1:])
    rounds = [key]
    for index in range(33):
        value = ((sg_rot(pending.pop(0), -8, 64) + key) & mask) ^ index
        pending.append(value)
        key = value ^ sg_rot(key, 3, 64)
        rounds.append(key)
    plain = (str(stamp) + "-" + license_id + "-8662").encode()
    padding = 16 - len(plain) % 16
    plain += bytes([padding]) * padding
    output = bytearray(sg_le(nonce))
    for offset in range(0, len(plain), 16):
        a, b = struct.unpack_from("<QQ", plain, offset)
        for key in rounds:
            b = key ^ ((a + sg_rot(b, -8, 64)) & mask)
            a = b ^ sg_rot(a, 3, 64)
        output.extend(struct.pack("<QQ", a, b))
    return base64.b64encode(output).decode()


def sg_xor(data, key):
    output = bytearray(len(data))
    for index, byte in enumerate(data):
        offset = (index * 4) & 28
        a, b = key[offset:offset + 2]
        value = (~(sg_rot(byte, 4, 8) + a) ^ b) & 255
        value = (sg_rot(value, 3, 8) + b) & 255
        output[-1 - index] = ~(value ^ a) & 255
    flag, old = output[-1] ^ output[-2], output[0]
    output[0] = (output[0] + ~flag) & 255
    output[1] = (output[1] + (output[0] ^ output[-1] ^ 254)) & 255
    output[2] = (output[2] + ((flag - old) ^ sg_rot(output[1], 3, 8) ^ 2)) & 255
    for index in range(len(output) - 4):
        output[index + 3] = (output[index + 3] + ~(sg_rot(output[index + 2], 3, 8) ^ output[index + 1] ^ (index + 3))) & 255
    output[-1] ^= output[-2]
    output[0] = ((output[0] ^ output[1]) + sum(output[1:])) & 255
    return bytes(output)


def sg_aes(data, stamp, mobile_tables=None, protocol_key=None, protocol_iv=None):
    """公开签名封装的置换运算，不用于保存或加密用户数据。"""
    if len(data) < 248:
        raise ValueError("签名封装长度不足")
    branch = stamp & 3
    box = SG_SBOX[branch * 256:(branch + 1) * 256]
    columns = ((1, 0, 2, 3), (2, 0, 3, 1), (0, 1, 3, 2), (1, 0, 2, 3))[branch]
    order = ((0, 9, 14, 11, 4, 13, 2, 7, 8, 1, 6, 15, 12, 5, 10, 3), (0, 9, 14, 15, 4, 13, 2, 7, 8, 1, 6, 3, 12, 5, 10, 11), (0, 9, 14, 7, 4, 13, 2, 11, 8, 1, 6, 3, 12, 5, 10, 15), (0, 9, 14, 11, 4, 13, 2, 7, 8, 1, 6, 15, 12, 5, 10, 3))[branch]
    initial = (0xca025ddc, 0x823dc546, 0xc9420583, 0xc298225f)[branch]
    # 两代协议仅共用运算骨架，表与位映射显式传入，避免运行期修改全局常量。
    wire, compact = (5, 6, 2, 4, 3, 1, 0, 7), (1, 6, 0, 7, 2, 4, 5, 3)
    if mobile_tables is not None:
        box, columns, order, initial, wire, compact = mobile_tables
    protocol_key = protocol_key if protocol_key is not None else bytes.fromhex("f1593376766ea98d34f31b057a9d5be4")
    schedule = bytearray(48)
    for index, byte in enumerate(protocol_key):
        schedule[index] = byte ^ ((initial >> ((index % 4) * 8)) & 255)
    rotation = 8
    for index in range(4, 12):
        previous = schedule[index * 4 - 4:index * 4]
        if index % 4 == 0:
            previous = bytes((((initial >> (rotation & 24)) & 255) ^ box[previous[1]], box[previous[2]], box[previous[3]], box[previous[0]]))
        rotation += 2
        for column in range(4):
            schedule[index * 4 + column] = previous[column] ^ schedule[index * 4 + column - 16]

    def block(source):
        result = bytearray(source)
        def add(offset):
            for index in range(16):
                result[index] ^= schedule[offset + (index // 4) * 4 + columns[index % 4]]
        add(0)
        for round_number in (1, 2):
            previous = bytes(result)
            for index in range(16):
                position = order[index]
                result[index] = box[previous[columns[position // 4] * 4 + position % 4]]
            if round_number == 1:
                previous = bytes(result)
                for index in range(16):
                    result[index] = previous[(index // 4) * 4 + columns[index % 4]]
                for column in range(4):
                    a, b, c, d = [result[column + index * 4] for index in range(4)]
                    total = a ^ b ^ c ^ d
                    for index, value in enumerate((a ^ b, b ^ c, c ^ d, d ^ a)):
                        doubled = ((value << 1) ^ (0x1b if value & 128 else 0)) & 255
                        result[column + index * 4] ^= total ^ doubled
            add(round_number * 16)
        return bytes(value ^ schedule[16 + index] for index, value in enumerate(result))

    plain = bytearray(32)
    for index in range(31):
        for part in range(8):
            plain[index] |= ((data[index * 8 + part] >> wire[part]) & 1) << compact[part]
    plain[31] = 1
    previous = protocol_iv if protocol_iv is not None else bytes.fromhex("1fe109a4125283f418de9e051a969e12")
    encrypted = bytearray()
    for offset in (0, 16):
        previous = block(bytes(a ^ b for a, b in zip(plain[offset:offset + 16], previous)))
        encrypted.extend(previous)
    output = bytearray(bytes([encrypted[31]]) + data)
    for index in range(31):
        value, offset = encrypted[index], 1 + index * 8
        for part in range(8):
            mask = 1 << wire[part]
            bits = ((value >> compact[part]) & 1) << wire[part]
            output[offset + part] = (output[offset + part] & ~mask) | (bits & mask)
    return bytes(output)


def sg_medusa(query, stamp, nonce, hash_random, envelope_random, device_id, iv, digest, body_digest, version):
    f13 = sg_f13(iv, stamp, digest, body_digest)
    payload = sg_proto(query, stamp, nonce, device_id, digest, body_digest, f13, version)
    # 公开协议派生常量；实际匿名身份与随机数在电视上临时生成。
    protocol_key = bytes.fromhex("8ebdfa3806ecc5cee79423e6029ed82540bc2218bb7eaef71cb691f7aa8aa2f5")
    key = sg_sm3(protocol_key + sg_le(hash_random) + protocol_key)
    high = (hash_random >> 16) & 255
    seed = sg_le(~(((high << 11) | (hash_random >> 24)) ^ (high >> 5) ^ high))
    payload = (bytes.fromhex("4001000000000000") + sg_xor(payload, key))[::-1]
    payload = bytes(byte ^ seed[(~index) & 3] for index, byte in enumerate(payload))
    check = 0x18000001 | ((digest[0] & 63) << 14) | ((f13[0] & 63) << 8)
    body = b"\x35" + sg_le(envelope_random) + sg_le(check) + payload + sg_le(hash_random)[2:]
    encrypted = sg_aes(body, stamp)
    header = bytes.fromhex("03000000f7e85ffad7d7dc3bd62ac87057cf6118")
    header = b"".join(sg_le(value ^ stamp) for value in struct.unpack("<5I", header))
    return header + sg_le(hash_random)[:2] + b"\0\x01" + encrypted


def sign_playback(params, body, stamp, device_id, gorgon_function, legacy_timestamp=True):
    """签名必须覆盖最终发送的查询和正文；每次重试重新生成。"""
    if not isinstance(params, dict) or params.get("version_name") != "7.1.3.32" or not isinstance(body, bytes) or len(body) > 65536 or type(stamp) is not int or not 1000 <= stamp < 0xffffffff * 1000 or not re.fullmatch(r"[1-9][0-9]{0,24}", str(device_id)):
        raise ValueError("播放签名参数无效")
    values = dict(params)
    timestamp = stamp // 1000
    if legacy_timestamp:
        values["ts"] = str(timestamp)
    else:
        # 新 GET 接口签名覆盖最终查询；不沿用旧 POST 的 ts 参数。
        values.pop("ts", None)
    # 仅改变毫秒票据选择参考协议已验证的分支，循环有明确上限。
    for offset in range(256):
        values["_rticket"] = str(stamp + offset)
        query = urlencode(sorted(values.items()))
        iv, digest, body_digest = sg_branch(query, body, timestamp)
        if (iv & 15) % 3 == 2:
            break
    else:
        raise ValueError("无法生成支持的播放签名")
    nonce, hash_random, envelope_random, helios_random = [secrets.randbits(32) for unused in range(4)]
    signature = sg_medusa(query, timestamp, nonce, hash_random, envelope_random, str(device_id), iv, digest, body_digest, values["version_name"])
    headers = {
        "X-Khronos": str(timestamp), "X-SS-Req-Ticket": values["_rticket"],
        "X-Helios": sg_helios(timestamp, helios_random), "X-Medusa": base64.b64encode(signature).decode(),
        "X-Gorgon": gorgon_function(query, body, timestamp, nonce & 65535),
        "X-Argus": base64.b64encode(sg_le(timestamp)).decode(),
        "X-Ladon": base64.b64encode(struct.pack(">I", timestamp)).decode(),
        "Sdk-Version": "2", "X-Xs-From-Web": "0", "X-Tt-Dt": "",
        "X-Tt-Store-Region": "cn", "X-Tt-Store-Region-Src": "did",
    }
    if not legacy_timestamp:
        for name in ("X-Tt-Dt", "X-Tt-Store-Region", "X-Tt-Store-Region-Src"):
            headers.pop(name)
    if body:
        headers["X-SS-STUB"] = body_digest.hex().upper()
    return query, headers

# SPDX-License-Identifier: GPL-3.0-only
"""播放请求 Argus551/Ladon 签名；电视本机计算，无第三方签名服务。"""
# 来源：ch6vip/fqapp 的 rust/src/sign/{argus,simon,ladon,protobuf}.rs，
# 以及 tsukiyo-zero/hongguoTV 的 Argus.kt；原作者署名与许可另见交付说明。
import base64
import hashlib
import re
import secrets
import struct
from urllib.parse import parse_qs, urlencode

from Crypto.Cipher import AES
from Crypto.Util.Padding import pad


MASK64 = (1 << 64) - 1
LICENSE_ID = 1611921764


class PlayerProto:
    """此协议的无符号 varint 截断到32位，与旧 Medusa 的 zigzag 不同。"""
    def __init__(self):
        self.data = bytearray()

    def varint(self, value):
        value &= 0xffffffff
        while value >= 128:
            self.data.append((value & 127) | 128)
            value >>= 7
        self.data.append(value)

    def integer(self, field, value):
        self.varint(field << 3)
        self.varint(value)

    def blob(self, field, value):
        value = value.encode("utf-8") if isinstance(value, str) else value
        self.varint((field << 3) | 2)
        self.varint(len(value))
        self.data.extend(value)


def player_simon_keys():
    # 公开协议固定派生参数，不是账号密钥；实际设备身份在本机匿名注册。
    key = list(struct.unpack("<4Q", bytes.fromhex("fc78e0a9657a0c748ce51559903ccf03510e51d3cff232d71343e88a321c5304")))
    for index in range(4, 72):
        value = sg_rot(key[index - 1], -3, 64) ^ key[index - 3]
        value ^= sg_rot(value, -1, 64)
        bit = (0x3dc94c3a046d678b >> ((index - 4) % 62)) & 1
        key.append((~key[index - 4] ^ value ^ bit ^ 3) & MASK64)
    return key


def player_argus(query, body, stamp, device_id, version, random_field, install_id="", aid=8662):
    bean, stats, device = PlayerProto(), PlayerProto(), PlayerProto()
    for field, value in ((1, 1077940818), (2, 2), (3, random_field)):
        bean.integer(field, value)
    for field, value in ((4, str(aid)), (5, device_id), (6, str(LICENSE_ID)),
                         (7, version), (8, "v04.04.05-ov-android")):
        bean.blob(field, value)
    bean.integer(9, 134744640)
    bean.blob(10, bytes(8))
    bean.integer(11, 0)
    bean.integer(12, stamp << 1)
    bean.blob(13, sg_sm3(hashlib.md5(body).digest() if body else bytes(16))[:6])
    bean.blob(14, sg_sm3(query.encode("utf-8"))[:6])
    for field, value in ((1, 1), (2, 1), (3, 1), (7, 0xc792eccc)):
        stats.integer(field, value)
    bean.blob(15, stats.data)
    bean.blob(16, install_id)
    bean.blob(20, "none")
    bean.integer(21, 738)
    device.blob(1, "NX551J")
    device.integer(2, 8196)
    device.integer(4, 0x80e0d800)
    bean.blob(23, device.data)
    bean.integer(25, 2)
    plain = pad(bytes(bean.data), 16)
    keys, encrypted = player_simon_keys(), bytearray()
    for position in range(0, len(plain), 16):
        left, right = struct.unpack_from("<2Q", plain, position)
        for key in keys:
            left, right = right, (left ^ (sg_rot(right, 1, 64) & sg_rot(right, 8, 64))
                                 ^ sg_rot(right, 2, 64) ^ key) & MASK64
        encrypted.extend(struct.pack("<2Q", left, right))
    magic = bytes.fromhex("f2f7fcfff2f7fcff")
    frame = magic + encrypted + bytes.fromhex("eafb2cfe8568519154")
    frame = bytes(value if index < 8 else value ^ magic[index % 8] for index, value in enumerate(frame))
    wrapped = pad(frame[::-1] + b"ao", 16)
    cipher = AES.new(bytes.fromhex("d31e3718288a1027baab59f146a09a9c"), AES.MODE_CBC,
                     bytes.fromhex("ea180a0336ed352fcd24e4d50018ae54"))
    return base64.b64encode(b"\xf2\x81" + cipher.encrypt(wrapped)).decode("ascii")


def player_ladon(stamp, random_bytes, aid=8662):
    words = list(struct.unpack("<4Q", hashlib.md5(random_bytes + str(aid).encode("ascii")).hexdigest().encode("ascii")))
    left, right, pending = words[0], words[1], words[2:]
    keys = [left]
    for index in range(34):
        value = ((sg_rot(right, -8, 64) + left) & MASK64) ^ index
        pending.append(value)
        value ^= sg_rot(left, 3, 64)
        keys.append(value)
        left, right = value, pending.pop(0)
    plain = pad(("%d-%d-%d" % (stamp, LICENSE_ID, aid)).encode("ascii"), 16)
    result = bytearray(random_bytes)
    for position in range(0, len(plain), 16):
        left, right = struct.unpack_from("<2Q", plain, position)
        for key in keys[:34]:
            right = key ^ ((left + sg_rot(right, -8, 64)) & MASK64)
            left = right ^ sg_rot(left, 3, 64)
        result.extend(struct.pack("<2Q", left, right))
    return base64.b64encode(result).decode("ascii")


def player_headers(query, body, install_id=""):
    if not isinstance(query, str) or len(query) > 16384 or not isinstance(body, bytes) or len(body) > 65536:
        raise ValueError("播放签名参数无效")
    values = parse_qs(query, keep_blank_values=True, max_num_fields=100)
    device, version, ticket = [values.get(key, []) for key in ("device_id", "version_name", "_rticket")]
    if (len(device) != 1 or not re.fullmatch(r"[1-9][0-9]{0,24}", device[0])
            or len(version) != 1 or version[0] not in ("7.1.3.32", "7.3.9.32")
            or values.get("aid") != ["8662"] or len(ticket) != 1
            or not re.fullmatch(r"[0-9]{13}", ticket[0])):
        raise ValueError("播放签名参数无效")
    stamp = int(ticket[0]) // 1000
    headers = {
        "X-SS-Req-Ticket": ticket[0], "X-Khronos": str(stamp),
        "X-Argus": player_argus(query, body, stamp, device[0], version[0], secrets.randbits(32), install_id),
        "X-Ladon": player_ladon(stamp, secrets.token_bytes(4)),
    }
    if body:
        headers["X-SS-STUB"] = hashlib.md5(body).hexdigest()
    return headers


def sign_player(params, body, stamp):
    """只对最终发送的查询签名；时间戳、注册身份与正文必须保持一致。"""
    if not isinstance(params, dict) or type(stamp) is not int or not 10**12 <= stamp < 0xffffffff * 1000:
        raise ValueError("播放签名参数无效")
    iid = params.get("iid")
    if not isinstance(iid, str) or not re.fullmatch(r"[1-9][0-9]{0,24}", iid):
        raise ValueError("播放签名缺少有效注册会话")
    if any(not isinstance(k, str) or not isinstance(v, str) or len(k) > 100 or len(v) > 4096
           for k, v in params.items()):
        raise ValueError("播放签名参数类型或长度无效")
    values = dict(params, _rticket=str(stamp))
    values.pop("ts", None)
    query = urlencode(sorted(values.items()))
    return query, player_headers(query, body, iid)

# SPDX-License-Identifier: GPL-3.0-only
"""播放 v5 协议；移植自 N3urda/hongguoTV 6672b55、tsukiyo-zero/hongguoTV d338994。

保留 drpys 22261ad 原始来源。2026-11-17 移植至 Python，校验边界并签名实际压缩字节。
2026-11-22 参考 aston314/hongguo-tv 0b4a623 的同身份 GET 恢复和零正文摘要。
2026-12-01 参考 bc2e41c 补齐清单版本字段，将证明字段 21 修正为线值 738。
"""
import base64
import gzip
import hashlib
import json
import re
import secrets
import struct
import time
from urllib.parse import urlencode, quote


# SPDX-License-Identifier: GPL-3.0-only
"""v5 公开协议常量；来源 N3urda/hongguoTV、tsukiyo-zero/hongguoTV，非账号凭据。"""
MOBILE_SBOX = bytes.fromhex(
    "53290fe9e51f316f90f74a7e034d367784ab49237cd0135cdc632c322fd3be0e2624a417ecd9151a7ff64f60730a87f9445ec6ada2f865d22b696c4188f24c0d"
    "f37b75510b939f6bc2fe6883e68bc8c722181ba0bdb08c9871b50c9a16b46eea8eed20ba4b8a14e0fcf1468dbbef05a93e5a9d7dcf06898635c1fd99f5de287a"
    "80c594daaab19b6279fbd75070cb52eb2555c456e39e7839853874e2f0013ac0b64742d8ca10e4b79c955de8b843ce4ed464a6a72ed508091c92e7b3eedd1e1d"
    "d12afac321618fa3d65f9167c982f43d66a53c6a1997585b346dbf9672ff37cdbc073b2dae11453304df00815476b2a13fccdb30b957a8acafe1274002485912"
    "38922563e36406d37a24100b7902a028044e218453c2a399199c9d13dc40c55ba67e502273850ebdc1a2e2188b8f2d9e3cb909b8c46a2a9f4a6dd93007eafa65"
    "b7b3a881aa908cc74f0ad76bbbb58617c37012ca05a469fd44e62eecf1e4272ce860c0ae5eadf99b20d8f0234174006f3f110d7657d01645d4eff8f71471cbfe"
    "1cb2f52648727bf3c9de55153e031b4d61757db63dbf7782eeafe9018a8891362fb14759ac32bab03b349aeb5a377c5156be4c8dfbe13a684bda39cf836697c8"
    "94545fe0f2491acea9fc6252f4ff1e0fe72bd2df6e67a7f635e5bcc6d1a5dd951d89960887a18eb40c785cdb1f80ed42299333ab98cdd67f316cd54346585dcc"
    "d759fb722789b08807cc0fda293f7e5e1819bb0353517020b31d3d00374952bea2c421e862040a9ec892a05b266b7a0d0cc316f483b81af39715657ffe32ad8d"
    "e0c13077646035236ee5363e5f900e9a7cf850a81cd9960b6df73317226f99eaa6fff15cec34acb98246639b918ab2851466a7cdfc4ad1b52c2ae95a58d3734e"
    "47ddd5b7560193f644ef9c408b7dee39b4d6aabf4de761e3252d4c7ba3843187745d55e6a5db05d42b45caed43c0c5d0b64bfa9d94a4a9d8f2f0e1a108dcfd28"
    "8fd2bc1fc7bd675412138169cb09249875ba3b68cfb11180afae104fc9789571c6dfce02413886796ae21e3c488cc21b9f423a066c2eabf98e2fdeeb5776e4f5"
    "d09a515ba58cbbab3e37b09fd4f6d9244df80512e84cd7956be301cf64f1429d58577cc241f3a2c655144f81aaf95a4e108da894b38970561ae9002619fbbac9"
    "1fa922ed202bfc62cb08e0de2a7f3631435f8b47c8a3c563b4db4071ce74c46da6fa696a9e282d1e825d663b93bfd56c48dce1884bb10fccea063929f746443f"
    "d830a4232e53da21a1f2d1bdfebc3a02c10a1b8ad31d04fd616590d272ac737e98eb33af60528716bee78ec0ee8699031177277d9cff32542c67caf5f4459168"
    "1335ae0e178f3409a7803db83892dde5b9b7f0c750e24aef077badd678a09b850b84ec1597e4963cb5e675df1c0d6fb618496ecd76c35c798325590c2fb27a5e"
)
MOBILE_HASH_TABLE = (
    0xebb64faf, 0x7aadcc2, 0xcf3187bf, 0xe01138ff, 0x6d0bfcff, 0x5a30a3be, 0xb41ad638, 0x34180eb8,
    0xf233eb6f, 0xb1a584cc, 0xccc30dc7, 0x47d1db51, 0xd55653de, 0x70a84fa1, 0x57473c12, 0xf76f0288,
    0x2c077f0a, 0xda0dcad0, 0xfbb86f6c, 0xfdc4cf00, 0x688a020d, 0xe676c6a6, 0x8cd6338b, 0x1a3c8d0e,
    0xcce8b06b, 0x6ad0ed0b, 0xa0522717, 0xdc71ac83, 0x2285db71, 0xd5b4dda6, 0x736f8650, 0x6560306c,
    0x617ce2a6, 0xe423417e, 0xa40e143, 0x544e4032, 0x88dffb2a, 0x716c1ae0, 0x4c467a88, 0x5b23bb3,
    0xe1d0b866, 0xbaa3dcb8, 0xae3374d3, 0xc3381a50, 0x1702f75b, 0xfe6da368, 0xf0b4cf48, 0x4e0ffbb8,
    0x72aad10d, 0x26c53a3d, 0xf2bce0f6, 0xb4557581, 0x4a257fdd, 0x8c3182a2, 0xab0b3b86, 0x3d5dfb14,
    0x4f103634, 0xd37b52d7, 0x444eff16, 0xeb0a33d1, 0x6ca86f6e, 0x284ba7, 0x8387cfa, 0x5fb37586,
)


# 公开协议常量，非账户凭据；匿名身份与进程随机数均在当前设备生成。
MOBILE_MAGIC = bytes.fromhex("2d4b4fca49750d433fb5ae2c226dcc56")
MOBILE_SIGN_KEY = bytes.fromhex("b23c2a470a20d105dc3f8c4438f8272ed46d6c89ffdcdedd5108698d26e9489d")
MOBILE_NONCE = secrets.token_urlsafe(18)
MOBILE_STARTED = int(time.time() * 1000)
MOBILE_ENDPOINT = "https://api5-normal-sinfonlineb.fqnovel.com/novel/player/multi_video_model/player/v1"
MOBILE_ALTERNATE_ENDPOINT = "https://api5-normal-sinfonlinea.fqnovel.com/novel/player/multi_video_model/player/v1"
MOBILE_RECOVERY_ENDPOINT = "https://api5-normal-sinfonlineb.fqnovel.com/reading/bookapi/video_tab/multi_video_model/v1/"


def mobile_digest(query_digest, body_digest, stamp):
    """协议第12分支的摘要；32种时间戳轮转由独立参考向量约束。"""
    seed = 0x9d4a97c2
    count = (seed + stamp) & 0xffffffff
    table = [sg_rot(value, -(count + 1)) for value in MOBILE_HASH_TABLE]
    shift = (count + 2) & 7
    data = (query_digest + body_digest + sg_le(stamp)
            + bytes(((value * 257) >> shift) & 255 for value in (0xfa, 0x45, 0x61, 0xd7))
            + bytes.fromhex("00000000000001a0"))
    # 摘要消息按大端字读取；时间戳字段自身仍按协议写入小端字节。
    words = list(struct.unpack(">16I", data))
    for index in range(112):
        left, right = words[index + 1], words[index + 14]
        words.append((words[index] + words[index + 9]
                      + (sg_rot(left, 14) ^ sg_rot(left, 25) ^ (left >> 3))
                      + (sg_rot(right, 13) ^ sg_rot(right, 15) ^ (right >> 10))) & 0xffffffff)
    initial = [sg_rot(value, -count) for value in
               (0x7aba4fc8, 0x67166507, 0x6403fa00, 0x340f512f, 984304912, 3005047866, 2874125293, 2152413264)]
    state = initial[:]
    for index in range(96):
        base = seed + index
        first = ((state[4] ^ state[0]) & state[1]) ^ state[4]
        second = sg_rot(state[1], 26) ^ sg_rot(state[1], 21) ^ sg_rot(state[1], 7)
        mixed = (words[base & 127] + first + second + table[base & 63] + state[6]) & 0xffffffff
        third = sg_rot(state[3], 30) ^ sg_rot(state[3], 19) ^ sg_rot(state[3], 10)
        majority = (state[3] & state[5]) | ((state[3] | state[5]) & state[2])
        old = state[7]
        state = state[-1:] + state[:-1]
        state[7] = (third + majority + mixed) & 0xffffffff
        state[0] = (old + mixed) & 0xffffffff
    digest = struct.pack(">8I", *((value + start) & 0xffffffff for value, start in zip(state, initial)))
    folded = bytes(left ^ right for left, right in zip(digest[:16], digest[16:]))
    check = 0x20220420
    for index, value in enumerate(folded[:12]):
        check = ((check >> 3) ^ check ^ value ^ (check << 7)) if index % 2 == 0 else ((check >> 5) ^ check ^ ~(value | (check << 11)))
        check &= 0xffffffff
    return folded + sg_le(((check | 4) ^ 0x1000000) | 0x20)


def mobile_carrier(data, stamp, key, iv):
    branch = stamp & 3
    columns = ((2, 0, 3, 1), (1, 3, 2, 0), (3, 2, 1, 0), (2, 3, 1, 0))[branch]
    order = ((0, 9, 14, 15, 4, 13, 2, 7, 8, 1, 6, 3, 12, 5, 10, 11),
             (0, 9, 14, 11, 4, 13, 2, 3, 8, 1, 6, 15, 12, 5, 10, 7),
             (0, 9, 14, 3, 4, 13, 2, 15, 8, 1, 6, 11, 12, 5, 10, 7),
             (0, 9, 14, 15, 4, 13, 2, 3, 8, 1, 6, 11, 12, 5, 10, 7))[branch]
    initial = (0xbbb5de72, 0xd4638d5b, 0x92a5f73b, 0x89f8a1c9)[branch]
    return sg_aes(data, stamp, (MOBILE_SBOX[branch * 256:(branch + 1) * 256], columns, order,
                               initial, (6, 5, 3, 4, 2, 7, 1, 0), (1, 7, 3, 6, 2, 0, 4, 5)), key, iv)


def mobile_proto(fields):
    output = SignProto()
    for field, value in fields:
        if isinstance(value, int):
            output.integer(field, value)
        elif value:
            output.blob(field, value)
    return bytes(output.data)


def mobile_medusa(query, body, stamp, values):
    digest = sg_sm3(query.encode("utf-8"))
    # 原仓库的无正文恢复请求使用全零摘要，不能使用 MD5(空字节)。
    body_digest = hashlib.md5(body).digest() if body else bytes(16)
    f13 = mobile_digest(digest, body_digest, stamp)
    device = mobile_proto(((1, 1), (2, 2), (3, "8662"), (4, values["device_id"]),
                           (5, MOBILE_NONCE), (6, "!noperm!"), (12, "Asia/Shanghai,8"), (13, "zh_CN"),
                           (22, values["os_version"]), (25, MOBILE_STARTED), (30, values["device_type"]),
                           (31, "HONOR"), (32, values["device_type"]), (34, "HONOR")))
    environment = mobile_proto(((6, "v04.10.03.04-bugfix"), (8, values["channel"]),
                                (12, device), (14, values["version_name"])))
    payload = mobile_proto(((1, MOBILE_MAGIC), (2, 5), (3, secrets.randbits(32)), (4, "8662"),
                            (5, values["device_id"]), (6, "646637794"), (7, values["version_name"]),
                            (8, "v04.10.03-ml-android"), (9, 0x040a0300), (10, bytes(8)),
                            (12, stamp), (13, f13), (14, digest[:6]),
                            (15, mobile_proto(((1, 1), (2, 1), (3, 1), (5, 1)))),
                            (17, stamp), (20, "none"), (21, 369), (23, environment),
                            (24, '{"cmr":16777216,"cmr2":16777216,"un_h":11,"vpn":0,"kd":0,"dyn":"","do":1,"tk":true}')))
    nonce = secrets.randbits(32)
    key = sg_sm3(MOBILE_SIGN_KEY + sg_le(nonce) + MOBILE_SIGN_KEY)
    high = (nonce >> 16) & 255
    seed = sg_le(~(((high << 11) | (nonce >> 24)) ^ (high >> 5) ^ high))
    transformed = (bytes(8) + sg_xor(payload, key))[::-1]
    transformed = bytes(value ^ seed[(~index) & 3] for index, value in enumerate(transformed))
    check = 0x18000001 | ((digest[0] & 63) << 14) | ((f13[0] & 63) << 8)
    packed = b"\xca" + sg_le(secrets.randbits(32)) + sg_le(check) + transformed + sg_le(nonce)[2:]
    encrypted = mobile_carrier(packed, stamp, hashlib.md5(MOBILE_SIGN_KEY[:16]).digest(),
                               hashlib.md5(MOBILE_SIGN_KEY[16:]).digest())
    prefix = sg_le(5) + MOBILE_MAGIC
    prefix = bytes(value ^ sg_le(stamp)[index & 3] for index, value in enumerate(prefix))
    return base64.b64encode(prefix + sg_le(nonce)[:2] + b"\0\1" + encrypted).decode("ascii")


def mobile_request(video_id, device, now, recovery=False):
    """签名实际发送的查询和正文；GET 恢复沿用 POST 的身份与版本参数。"""
    if (not isinstance(video_id, str) or not re.fullmatch(r"[1-9][0-9]{0,24}", video_id)
            or not isinstance(device, dict) or type(now) is not int or not 10**12 <= now < 0xffffffff * 1000
            or type(recovery) is not bool):
        raise ValueError("播放请求参数无效")
    for field in ("device_id", "iid"):
        if not isinstance(device.get(field), str) or not re.fullmatch(r"[1-9][0-9]{0,24}", device[field]):
            raise ValueError("播放注册身份无效")
    if not isinstance(device.get("cdid"), str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,100}", device["cdid"]):
        raise ValueError("播放安装标识无效")
    values = dict(aid="8662", app_name="novelread", version_code="74332", version_name="7.4.3.32",
                  manifest_version_code="74332",
                  channel="vivo_8662_64", device_platform="android", device_type="PGT-AN10", os_version="12",
                  update_version_code="74332", iid=device["iid"], cdid=device["cdid"], device_id=device["device_id"])
    if recovery:
        # 顺序与原仓库一致；以下参数必须加入最终查询后再计算签名。
        values.update(video_id=video_id, video_id_type="0", device_level="1", need_all_video_definition="1",
                      need_mp4_align="0", use_os_player="0", video_platform="1024", source="0", from_video_id="")
        body = b""
    else:
        payload = {"biz_param": {"detail_page_version": 0, "device_level": 1, "disable_digg_stat": False,
                                "disable_video_relate_book": False, "need_all_video_definition": True,
                                "need_mp4_align": False, "use_os_player": False, "use_server_dns": False, "video_platform": 1024},
                   "mixed_video_id_map": {"1004": [video_id]}, "dr_scene": "player"}
        body = gzip.compress(json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode("utf-8"), mtime=0)
    stamp = now // 1000
    for offset in range(1024):
        values["_rticket"] = str(now + offset)
        query = urlencode(values, quote_via=quote)
        if sg_branch(query, body, stamp)[0] & 15 == 12:
            break
    else:
        raise ValueError("播放签名分支生成失败")
    headers = {"X-Khronos": str(stamp),
               "X-Helios": sg_helios(stamp, secrets.randbits(32), "646637794"),
               "X-Medusa": mobile_medusa(query, body, stamp, values)}
    if recovery:
        headers.update({"User-Agent": "com.phoenix.read/73932 (Linux; U; Android 16; zh_CN; 25053RT47C; Build/BP2A.250605.031.A3; Cronet/TTNetVersion:04657795 2026-01-23 QuicVersion:c67e9834 2025-09-08)",
                        "Accept": "application/json; charset=utf-8", "Accept-Language": "zh-CN,zh;q=0.9"})
    else:
        headers.update({"User-Agent": "com.phoenix.read/73932 (Linux; U; Android 12; zh_CN_#Hans; PGT-AN10; Build/V417IR;tt-ok/3.12.13.20)",
                        "Accept": "application/json", "Content-Encoding": "gzip", "Content-Type": "application/json; charset=utf-8",
                        "X-SS-STUB": hashlib.md5(body).hexdigest().upper()})
    return query, body, headers


WEB = "https://hongguoduanju.com"
API = "https://api5-normal-sinfonlineb.fqnovel.com"
PLAYBACK_ALTERNATE = "https://api5-normal-hl.fqnovel.com"
PLAYBACK_PATH = "/novel/player/multi_video_model/v1/"
PLAYBACK_TAB_PATH = "/reading/bookapi/video_tab/multi_video_model/v1/"
APP_DETAIL_PATH = "/novel/player/video_detail/v1/"
PLAYBACK_COOKIE_NAMES = frozenset(("install_id", "ttreq", "store-region", "store-region-src"))
WEB_UA = "Mozilla/5.0 (Android TV; HongguoTV)"
APP_UA = "com.phoenix.read/73532 (Linux; U; Android 16; zh_CN; 25053RT47C; Build/BP2A.250605.031.A3; Cronet/TTNetVersion:04657795 2026-01-23 QuicVersion:c67e9834 2025-09-08)"
PLAY_UA = "com.phoenix.read/71532 (Linux; U; Android 9; SM-N9860; Build/PQ3A.190705.10241111;tt-ok/3.12.13.20)"
MAX_JSON = 5 * 1024 * 1024
PLAYBACK_SETTINGS_URL = "https://fastly.jsdelivr.net/gh/li7573185/hongguo-tvbox@main/hongguo_v25.json"  # 打包时固定为该版本自己的影视仓配置。
# v25 发布包打开真果鉴/guoapp 使用的 7.3.9.32 video_tab GET 回退。
# v24 及更早版本保持原有请求顺序。
REFERENCE_VIDEO_TAB_FALLBACK = True
DEFAULT_PLAYBACK_SETTINGS = {"revision": 1, "preferredHeight": 720, "replaySeconds": 180}
EPISODE_RETENTION = 24 * 60 * 60
FINISHED_RETENTION = 30 * EPISODE_RETENTION
# v22 核验时使用的剧名仅用于核对旧目录，显示名称始终取自本次官网。
V22_TITLES = {
    "7712033187060255768": "鬼域新序",
    "7717114600717569048": "异域新序第二季",
    "7717144511784176702": "聚宝仙盆之杂灵根才是真BOSS第十八季",
}
SEARCH_PATH = "/api/search/result"
CATALOG_PAGES = ("/", "/category/real-drama", "/category/comic-drama", "/category/ai-drama")
NEW_PAGES = {"/rank/new-comic-drama": "comic-new", "/rank/new-real-drama": "real-new"}
SEASON = re.compile(r"第[一二三四五六七八九十百零0-9]{1,5}季$")
RANKS = {
    "hot-drama": "热播榜", "hot-comic-drama": "漫剧榜", "recommend": "推荐榜", "must-watch": "必看榜",
    "new-rank": "新剧榜", "hot-search": "热搜榜", "chase-update": "追更榜", "followed": "收藏榜",
    "prestige": "臻果榜", "hot-real-drama": "真人短剧", "hot-ai-drama": "AI 短剧",
}
# 标识取自上游分类选择器，首屏仍核验实际选中项，避免默认榜冒充。
APP_RANKS = {
    "recommend": "ranklist_hot_sc", "must-watch": "ranklist_must_watch",
    "new-rank": "ranklist_new_rank_sc", "hot-search": "ranklist_hot_search_sc",
    "chase-update": "ranklist_chase_update", "followed": "ranklist_followed", "prestige": "ranklist_prestige",
}


def show_notice(message):
    """搜索在工作线程执行，提示交给主线程，失败不影响结果返回。"""
    try:
        from java import cast, dynamic_proxy, jclass
        platform = cast("com.chaquo.python.android.AndroidPlatform", jclass("com.chaquo.python.Python").getPlatform())
        context = platform.getApplication()

        class Notice(dynamic_proxy(jclass("java.lang.Runnable"))):
            def run(self):
                jclass("android.widget.Toast").makeText(context, message, 1).show()

        jclass("android.os.Handler")(jclass("android.os.Looper").getMainLooper()).post(Notice())
    except Exception:
        pass


class EmptyResponse(RuntimeError):
    def __init__(self, message="返回空内容", origin=""):
        super().__init__(message)
        self.origin = origin


class PlaybackBackoff(RuntimeError):
    """服务器要求等待，不将此类空响应视为可立即换域恢复的故障。"""

    def __init__(self, message="服务要求等待", retry_after=""):
        super().__init__(message)
        self.seconds = 600
        if re.fullmatch(r"[0-9]{1,10}", retry_after):
            self.seconds = max(1, int(retry_after))
        elif retry_after:
            try:
                self.seconds = max(1, parsedate_to_datetime(retry_after).timestamp() - time.time())
            except (TypeError, ValueError, OverflowError, OSError):
                pass


class TemporaryDetailError(RuntimeError):
    """详情服务偶发的 110001 未知异常，区别于拒绝、限流或无效目录。"""


class DetailUnavailable(RuntimeError):
    """详情服务发生短暂的网关错误。"""


DETAIL_TRANSIENT = (DetailUnavailable, EmptyResponse, requests.Timeout, requests.ConnectionError,
                    requests.exceptions.ChunkedEncodingError)
CATALOG_TRANSIENT = (TemporaryDetailError,) + DETAIL_TRANSIENT


def episode_count(value):
    if isinstance(value, str) and re.fullmatch(r"[1-9][0-9]{0,3}", value):
        value = int(value)
    return value if type(value) is int and 1 <= value <= 2000 else None


def matches_series(row, series_id, required=True):
    owners = [str(row[key]) for key in ("series_id_str", "series_id") if row.get(key) is not None]
    return (not required or bool(owners)) and all(owner == series_id for owner in owners)


def published_count(series):
    """使用已上线集数，不按计划总集数生成选集。"""
    info = series.get("series_episode_info")
    if isinstance(info, dict) and "episode_cnt" in info:
        return episode_count(info["episode_cnt"])
    return episode_count(series.get("episode_cnt"))


def finished_edition(series, legacy_title=None):
    """只给官网当前确认完结、上线信息齐全的免费剧生成版本标记。"""
    count = published_count(series)
    info = series.get("series_episode_info")
    previews = series.get("vid_list")
    if (not count or not isinstance(info, dict) or info.get("series_status") != 1
            or episode_count(info.get("episode_total_cnt")) != count
            or not re.fullmatch(r"全\s*%d\s*集" % count, str(series.get("episode_right_text", "")))
            or series.get("pay_type") != 0 or series.get("disable_play") or series.get("reservationOnly")
            or not series.get("series_name") or not series.get("first_visible_time")
            or not isinstance(previews, list) or not 1 <= len(previews) <= count
            or not all(isinstance(v, str) and 0 < len(v) <= 128 for v in previews)
            or len(set(previews)) != len(previews)):
        return None
    identity = [series.get("series_id"), count, series["first_visible_time"], previews]
    if legacy_title:
        identity.insert(1, legacy_title)
    return hashlib.sha256(encode_json(identity)).hexdigest()


def detail_notice(error):
    if isinstance(error, TemporaryDetailError):
        return "P11：红果暂未返回本剧集号，请稍后点选本集重试"
    if isinstance(error, PlaybackBackoff):
        return "P08：红果要求等待，请稍后再打开本剧"
    if isinstance(error, EmptyResponse):
        return "P12：红果分集目录返回空内容，请稍后重新打开本剧"
    if isinstance(error, DETAIL_TRANSIENT):
        return "P12：红果详情连接中断或超时，请稍后重试"
    return "P13：未取得有效剧集目录，请返回后重新打开本剧"


def position_list(item, count, error):
    # 这是本地集序号，不是媒体编号。点播时只能解析到已核对的同剧目录。
    code = "P11" if isinstance(error, TemporaryDetailError) else "P12"
    item["vod_play_from"] = "红果短剧"
    item["vod_remarks"] = "共 %d 集 · 点播时核对集号" % count
    item["vod_content"] = ("【%s 集号待确认】已取得 0/%d 个集号，选集时会自动重试。\n" % (code, count)
                           + item.get("vod_content", ""))
    item["vod_play_url"] = "#".join("第%d集$%s:ep%dof%d" % (n, item["vod_id"], n, count)
                                    for n in range(1, count + 1))
    return {"list": [item]}


class SearchUnavailable(RuntimeError):
    """官网搜索未返回结果页，暂时只在可浏览的片单里匹配。"""


class MediaReadError(RuntimeError):
    """视频地址未返回可用分段；准备播放时可尝试同格式备用地址。"""


class MediaGatewayError(MediaReadError):
    """视频服务器网关临时不可用。"""


class ShortMediaRead(ValueError):
    """服务器提前结束了一个已经确认区间的响应。"""


class MediaAddressRejected(MediaReadError):
    """CDN 拒绝或找不到当前地址；仅开播准备阶段允许重新取址一次。"""


def require_id(value):
    value = str(value)
    if not re.fullmatch(r"[1-9][0-9]{0,24}", value):
        raise ValueError("剧集编号无效")
    return value


def encode_json(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode("utf-8")


class LocalLists:
    """影视仓私有目录，仅保存作品元数据、有序集号和已验证的播放设置。"""
    def __init__(self):
        self.folder = None
        try:
            from java import cast, jclass
            platform = cast("com.chaquo.python.android.AndroidPlatform", jclass("com.chaquo.python.Python").getPlatform())
            directory = platform.getApplication().getNoBackupFilesDir()
            root = str(directory.getAbsolutePath())
            if os.path.isabs(root):
                folder = os.path.join(root, "hongguo_tvbox")
                os.makedirs(folder, exist_ok=True)
                self.folder = folder
        except Exception:
            # 无 Android 环境、存储已满或宿主不提供目录时仍可使用内存版本。
            pass

    def read(self, name):
        if self.folder:
            try:
                with open(os.path.join(self.folder, name), "rb") as stream:
                    data = stream.read(MAX_JSON + 1)
                rows = json.loads(data) if len(data) <= MAX_JSON else None
                if isinstance(rows, list):
                    return rows
            except (OSError, ValueError, RecursionError):
                pass
        return []

    def write(self, name, rows):
        if not self.folder:
            return
        path = os.path.join(self.folder, name)
        temp = path + "." + secrets.token_hex(8) + ".tmp"
        try:
            data = encode_json(rows)
            if len(data) > MAX_JSON:
                return
            with open(temp, "xb") as stream:
                stream.write(data)
            os.replace(temp, path)
        except (OSError, TypeError, ValueError):
            try:
                os.unlink(temp)
            except OSError:
                pass


class PlaybackSettings:
    """仅同步本版配置中三个有界的整数。设置读取和视频读取各自独立。"""
    def __init__(self, store):
        self.store = store
        self.current = dict(DEFAULT_PLAYBACK_SETTINGS)
        self.lock = threading.Lock()
        self.next_check = 0
        self.stopped = False
        if PLAYBACK_SETTINGS_URL:
            self.filename = "settings-" + hashlib.sha256(PLAYBACK_SETTINGS_URL.encode()).hexdigest()[:16] + ".json"
            rows = store.read(self.filename)
            if len(rows) == 1 and self.accepts(rows[0]):
                self.current = rows[0]

    def accepts(self, row):
        return (isinstance(row, dict) and row.keys() == DEFAULT_PLAYBACK_SETTINGS.keys()
                and all(type(value) is int for value in row.values())
                and self.current["revision"] < row["revision"] <= 2147483647
                and row["preferredHeight"] in (480, 540, 720, 1080)
                and 0 <= row["replaySeconds"] <= 300)

    def check(self):
        if not PLAYBACK_SETTINGS_URL:
            return
        with self.lock:
            now = time.monotonic()
            if self.stopped or now < self.next_check:
                return
            self.next_check = now + 1800
        try:
            threading.Thread(target=self.refresh, daemon=True).start()
        except (RuntimeError, OSError):
            pass

    def refresh(self):
        try:
            with requests.Session() as session:
                session.trust_env = False
                with session.get(PLAYBACK_SETTINGS_URL, timeout=(2, 3),
                                 stream=True, allow_redirects=False) as response:
                    if response.status_code != 200:
                        return
                    raw = bytearray()
                    for chunk in response.iter_content(4096):
                        raw.extend(chunk)
                        if len(raw) > 16384:
                            return
            config = json.loads(raw)
            if not isinstance(config, dict):
                return
            sites = config.get("sites")
            if (not isinstance(sites, list) or len(sites) != 1 or not isinstance(sites[0], dict)
                    or sites[0].get("api") != PLAYBACK_SETTINGS_URL[:-4] + "py"):
                return
            row = config.get("hongguoPlayback")
            with self.lock:
                if self.stopped or not self.accepts(row):
                    return
                self.current = row
                self.store.write(self.filename, [row])
        except (OSError, requests.RequestException, ValueError, RecursionError):
            return

    def close(self):
        with self.lock:
            self.stopped = True


def playback_cookie_header(cookies):
    """只回送匿名注册的必要字段，防止账号 Cookie 或响应头注入进入播放请求。"""
    pairs = []
    for name in sorted(PLAYBACK_COOKIE_NAMES):
        value = cookies.get(name)
        if value is None:
            continue
        if not isinstance(value, str) or not re.fullmatch(r"[\x21\x23-\x2b\x2d-\x3a\x3c-\x5b\x5d-\x7e]{1,4096}", value):
            raise ValueError("匿名播放会话字段无效")
        pairs.append(name + "=" + value)
    result = "; ".join(pairs)
    if len(result) > 8192:
        raise ValueError("匿名播放会话超过长度限制")
    return result


def device_key(seed):
    if len(seed) != 32:
        raise ValueError("设备随机参数长度无效")
    # 这是协议公开盐值，不是用户凭证；每次注册的密钥由随机种子派生。
    salt = bytes.fromhex("4dd4c2e6b83162090e52b3c7a6733ba41cb2462b829ab58a196b39db57177524f49baf7f08e8d68d26a72e37c1a95a2f1f05a51892aef2949732b62a38aadd58")
    return hashlib.sha512(hashlib.sha512(seed).digest() + salt).digest()


def encode_device(payload, seed):
    compressed = gzip.compress(payload, compresslevel=9, mtime=0)
    compressed = b"\x1f\x8b\x08\x00\x00\x00\x00\x00\x00\x00" + compressed[10:]
    key = device_key(seed)
    cipher = AES.new(key[:16], AES.MODE_CBC, key[16:32])
    return b"tc\x05\x10\x00\x00" + seed + cipher.encrypt(pad(hashlib.sha512(compressed).digest() + compressed, 16))


def decode_device(data):
    if len(data) < 118 or data[:6] != b"tc\x05\x10\x00\x00" or (len(data) - 38) % 16:
        raise ValueError("设备注册响应结构无效")
    key = device_key(data[6:38])
    plain = unpad(AES.new(key[:16], AES.MODE_CBC, key[16:32]).decrypt(data[38:]), 16)
    if len(plain) < 64 or not secrets.compare_digest(plain[:64], hashlib.sha512(plain[64:]).digest()):
        raise ValueError("设备注册响应校验失败")
    with gzip.GzipFile(fileobj=io.BytesIO(plain[64:])) as stream:
        result = stream.read(MAX_JSON + 1)
    if len(result) > MAX_JSON:
        raise ValueError("设备注册响应过大")
    return result


def gorgon(query, body, stamp, nonce):
    # GET 无正文使用零摘要；MD5(空字节) 与协议规定的零摘要不同。
    body_digest = hashlib.md5(body).digest()[:4] if body else bytes(4)
    data = bytearray(hashlib.md5(query.encode()).digest()[:4] + body_digest + b"\x00" * 4 + struct.pack("<I", 67503104) + struct.pack(">I", stamp))
    key = [0x4a, 0x40, 0x16, nonce >> 8, 0x47, 0x6c, 1, nonce & 255]
    state = list(range(256))
    index = 0
    for offset in range(256):
        index = (index + state[offset] + key[offset % 8]) & 255
        state[offset] = state[index]
    index = 0
    for offset in range(20):
        index += state[offset + 1]
        value = state[index & 255]
        state[offset + 1] = value
        data[offset] ^= state[(value * 2) & 255]
    for offset in range(20):
        value = ((data[offset] << 4) | (data[offset] >> 4)) & 255
        value ^= data[offset + 1] if offset < 19 else data[0]
        data[offset] = (~(int(format(value, "08b")[::-1], 2) ^ 20)) & 255
    return (bytes([0x84, 4, nonce & 255, nonce >> 8, 0x40, 1]) + data).hex()


def app_query(version="73532"):
    return dict(ac="wifi", aid="8662", app_name="novelread", channel="update_64", device_brand="Redmi", device_platform="android", device_type="25053RT47C", dpi="520", language="zh", manifest_version_code=version, os="android", os_api="36", os_version="16", resolution="1280*2772", ssmix="a", update_version_code=version, version_code=version, version_name="7.3.5.32" if version == "73532" else "7.1.3.32")


class Client:
    def __init__(self, lists=None):
        self.session = requests.Session()
        self.session.trust_env = False
        self.device = None
        self.playback_cookies = {}
        self.device_lock = threading.Lock()
        self.last_identity_refresh = float("-inf")
        self.episode_cache = {}
        self.starter_editions = {}
        self.episode_lock = threading.Lock()
        self.lists = lists
        if lists:
            wall, now = time.time(), time.monotonic()
            for entry in lists.read("episodes-v1.json")[-32:]:
                if not isinstance(entry, list) or len(entry) not in (3, 4):
                    continue
                identifier, stamp, ids = entry[:3]
                edition = entry[3] if len(entry) == 4 else None
                if edition is not None and not re.fullmatch("[0-9a-f]{64}", str(edition)):
                    continue
                lifetime = FINISHED_RETENTION if edition else EPISODE_RETENTION
                if (type(stamp) not in (int, float) or not wall - lifetime < stamp <= wall
                        or not isinstance(ids, list) or not 1 <= len(ids) <= 2000):
                    continue
                try:
                    ordered = tuple(require_id(vid) for vid in ids)
                    if len(set(ordered)) == len(ordered):
                        self.episode_cache[require_id(identifier)] = (now - (wall - stamp), ordered, edition)
                except ValueError:
                    continue

    def _save_episodes_locked(self):
        if self.lists and self.lists.folder:
            now, wall = time.monotonic(), time.time()
            self.lists.write("episodes-v1.json", [
                [key, wall - (now - stamp), ids, tag] for key, (stamp, ids, tag) in self.episode_cache.items()
                if 0 <= now - stamp < (FINISHED_RETENTION if tag else EPISODE_RETENTION)])

    def check_edition(self, series_id, series, previous_title):
        """升级 v22 目录标记；只允许片名不同，核验时间和编号保持原值。"""
        edition = finished_edition(series)
        if not edition:
            return None
        names = (series["series_name"], previous_title, V22_TITLES.get(series_id))
        legacy = {finished_edition(series, title) for title in names if title}
        with self.episode_lock:
            entry = self.episode_cache.get(series_id)
            if entry and entry[2] in legacy:
                self.episode_cache[series_id] = (entry[0], entry[1], edition)
                self._save_episodes_locked()
            backup = STARTER_CATALOG.get(series_id)
            if backup and backup[1] in legacy:
                self.starter_editions[series_id] = edition
        return edition

    def recent_ids(self, series_id, count, lifetime, edition=None):
        with self.episode_lock:
            entry = self.episode_cache.get(series_id)
        # 首次打开时，只有实时目录临时出错且本次官网版本一致才查随包备份。
        # 不重写核验时间，也不把备份伪装成本机实时查询成功。
        if not entry and edition and lifetime == FINISHED_RETENTION:
            backup = STARTER_CATALOG.get(series_id)
            if backup:
                stamp, tag, ids = backup
                if (self.starter_editions.get(series_id, tag) == edition and 0 <= time.time() - stamp < lifetime
                        and len(ids) == count == len(set(ids))):
                    return [require_id(vid) for vid in ids]
        if entry and entry[2] and entry[2] != edition:
            return None
        if entry and not entry[2]:
            lifetime = min(lifetime, EPISODE_RETENTION)
        if (entry and type(count) is int and len(entry[1]) == count
                and 0 <= time.monotonic() - entry[0] < lifetime):
            return list(entry[1])
        return None

    def read(self, url, method="GET", data=None, headers=None, isolated=False, response_cookies=None,
             catalog_lookup=False):
        # 固定上游域名，避免网页提供的地址让插件访问用户内网。
        parsed = urlparse(url)
        allowed = parsed.hostname in {"hongguoduanju.com", "api5-normal-sinfonlineb.fqnovel.com", "log.snssdk.com"}
        alternate = parsed.hostname == "api5-normal-hl.fqnovel.com" and parsed.path == PLAYBACK_PATH and method == "POST" and isolated
        mobile = (parsed.hostname in {"api5-normal-sinfonlinea.fqnovel.com", "api5-normal-sinfonlineb.fqnovel.com"}
                  and parsed.path == "/novel/player/multi_video_model/player/v1" and method == "POST" and isolated)
        if parsed.path.startswith("/novel/player/multi_video_model/player"):
            # 主域也用于榜单，但播放新路径必须满足与备用域相同的隔离约束。
            allowed = mobile
        compatible = parsed.hostname == "vas-lf-x.snssdk.com" and method == "GET" and isolated
        if compatible:
            validate_model_url(url)
        if parsed.scheme != "https" or parsed.username or parsed.password or parsed.port not in (None, 443) or not (allowed or alternate or compatible or mobile):
            raise ValueError("接口地址不在允许范围内")
        if response_cookies is not None and not (parsed.hostname == "log.snssdk.com"
                and parsed.path == "/service/2/device_register/" and method == "POST" and isolated):
            raise ValueError("只允许从匿名注册响应收集会话信息")
        head = {"User-Agent": WEB_UA}
        if not isolated:
            head["Referer"] = WEB + "/"
        head.update(headers or {})
        session = requests.Session() if isolated else self.session
        collected_cookies = {}
        try:
            if isolated:
                # 播放和匿名注册均不依赖登录 Cookie，隔离请求避免沿用旧身份。
                session.trust_env = False
                head["Connection"] = "close"
            search = parsed.hostname == "hongguoduanju.com" and parsed.path == SEARCH_PATH
            catalog = parsed.hostname == "hongguoduanju.com" and (catalog_lookup or parsed.path in CATALOG_PAGES)
            detail = parsed.path == APP_DETAIL_PATH or (parsed.hostname == "hongguoduanju.com" and parsed.path == "/detail")
            timeout = (2, 3) if search else (8, 20)
            if detail:
                timeout = (3, 5)
            if catalog:
                timeout = (1.5, 2)
            with session.request(method, url, data=data, headers=head, timeout=timeout, allow_redirects=False, stream=True) as response:
                retry_after = bool(response.headers.get("Retry-After", "").strip())
                if response.status_code == 429 or (retry_after and (search or catalog or detail)):
                    raise PlaybackBackoff("红果接口要求等待，请稍后重试", response.headers.get("Retry-After", "").strip())
                if detail and response.status_code in (502, 503, 504):
                    raise DetailUnavailable("详情服务暂时不可用")
                if search and response.status_code == 444:
                    raise SearchUnavailable("搜索接口返回 HTTP 444")
                if response.status_code != 200:
                    raise RuntimeError("红果接口返回 HTTP %d" % response.status_code)
                chunks, size = [], 0
                for chunk in response.iter_content(65536):
                    size += len(chunk)
                    if size > MAX_JSON:
                        raise ValueError("接口响应超过大小限制")
                    chunks.append(chunk)
                if response_cookies is not None:
                    collected_cookies = {cookie.name: cookie.value for cookie in getattr(response, "cookies", ())
                                         if cookie.name in PLAYBACK_COOKIE_NAMES}
                    playback_cookie_header(collected_cookies)
        finally:
            if isolated:
                session.close()
        result = b"".join(chunks)
        if not result.strip():
            if retry_after:
                raise PlaybackBackoff("红果接口要求等待，请稍后重试")
            raise EmptyResponse("红果接口返回空内容，请稍后重试")
        if response_cookies is not None:
            response_cookies.update(collected_cookies)
        return result

    def register(self):
        with self.device_lock:
            if self.device:
                return self.device
            stamp = int(time.time() * 1000)
            cdid, client_id, open_id = str(uuid.uuid4()), str(uuid.uuid4()), secrets.token_hex(8)
            header = dict(aid=8662, access="wifi", app_version="7.3.5.32", app_version_minor="", channel="update_64", device_brand="Redmi", device_manufacturer="Redmi", device_model="25053RT47C", device_category="phone", device_platform="android", os="Android", os_api=36, os_version="16", density_dpi=520, display_density="xxxhdpi", resolution="2772x1280", language="zh", timezone=8, tz_name="Asia/Shanghai", tz_offset=28800, region="CN", package="com.phoenix.read", version_code=73532, manifest_version_code=73532, update_version_code=73532, apk_first_install_time=stamp, cdid=cdid, clientudid=client_id, openudid=open_id, cpu_abi="arm64-v8a", display_name="红果短剧", sdk_version="3.7.2", sdk_target_version=29, sdk_flavor="china", guest_mode=0, is_system_app=0, not_request_sender=0, oaid_may_support=True, ipv6_list=[], sim_serial_number=[], custom=dict(is_android_fold=0, filter_warn=0, web_ua="", is_android_pad=0, client_ipv4=""))
            body = encode_device(encode_json(dict(magic_tag="ss_app_log", header=header, _gen_time=stamp)), secrets.token_bytes(32))
            query = app_query()
            query.update(cdid=cdid, openudid=open_id, tt_data="a", ts=str(stamp // 1000), _rticket=str(stamp), package="com.phoenix.read")
            encoded = urlencode(sorted(query.items()))
            headers = {"User-Agent": APP_UA, "Content-Type": "application/octet-stream;tt-data=a", "Accept": "application/json; charset=utf-8,application/x-protobuf", "Content-Encoding": "gzip", "X-Tt-Request-Tag": "t=0;n=1", "Log-Encode-Type": "gzip", "Lc": "102", "Sdk-Version": "2", "Passport-Sdk-Version": "60755", "Passport-Sdk-Settings": "device_transfer_s_0,device_transfer_ab_1", "X-SS-DP": "8662", "X-Vc-Bdturing-Sdk-Version": "4.0.3.cn", "X-Tt-Store-Region": "cn", "X-Tt-Store-Region-Src": "did", "X-Khronos": str(stamp // 1000), "X-Argus": base64.b64encode(struct.pack("<I", stamp // 1000)).decode(), "X-SS-Req-Ticket": str(stamp), "X-SS-STUB": hashlib.md5(body).hexdigest(), "X-Gorgon": gorgon(encoded, body, stamp // 1000, secrets.randbelow(65536))}
            # 注册若携带上次的 install_id Cookie，服务端可能仍返回旧身份，
            # 导致空响应后的恢复失效。使用隔离连接，也不污染榜单会话。
            cookies = {}
            raw = self.read("https://log.snssdk.com/service/2/device_register/?" + encoded, "POST", body, headers,
                            isolated=True, response_cookies=cookies)
            result = json.loads(decode_device(raw) if raw.startswith(b"tc\x05") else raw)
            device = {"cdid": cdid, "device_id": require_id(result.get("device_id_str") or result.get("device_id")), "iid": require_id(result.get("install_id_str") or result.get("install_id"))}
            if cookies.get("install_id", device["iid"]) != device["iid"]:
                raise ValueError("匿名会话与注册身份不一致")
            # 注册请求仍不带旧 Cookie；仅成功后替换本次身份对应的播放会话。
            self.playback_cookies = cookies
            self.device = device
            return self.device

    def app_detail(self, series_id):
        """读取官方 App 详情，取得网页预览接口没有提供的完整数字集号。"""
        series_id = require_id(series_id)
        body = encode_json({"series_id": series_id, "biz_param": {
            "caller_scene": "single_col", "detail_page_version": 0,
            "from_video_id": "", "need_all_video_definition": False,
            "need_mp4_align": False, "source": 4, "video_id_type": 1,
        }})
        query = app_query("71332")
        query.update(self.register())
        stamp = int(time.time() * 1000)
        encoded_query, signature = sign_playback(query, body, stamp, query["device_id"], gorgon)
        headers = {"User-Agent": APP_UA.replace("/73532 ", "/71332 ", 1),
                   "Content-Type": "application/json; charset=utf-8",
                   "Accept": "application/json; charset=utf-8,application/x-protobuf"}
        headers.update(signature)
        raw = self.read(API + APP_DETAIL_PATH + "?" + encoded_query, "POST", body, headers, isolated=True)
        try:
            payload = json.loads(raw)
        except (TypeError, ValueError) as error:
            raise ValueError("官方详情响应不是有效 JSON") from error
        if not isinstance(payload, dict):
            raise ValueError("官方详情结构无效")
        code = str(payload.get("code", payload.get("Code", 0)))
        message = payload.get("message") or payload.get("msg") or payload.get("Message")
        if code == "110001" and message == "未知异常":
            raise TemporaryDetailError("详情服务暂时异常")
        if code != "0":
            raise RuntimeError("官方详情接口拒绝了请求")
        return payload

    def official_episode_ids(self, series_id, expected_count=None, fallback_age=1800, edition=None):
        """从官方详情响应提取真实集号，不把预览编号转换或猜测成可播放编号。"""
        series_id = require_id(series_id)
        cached = self.recent_ids(series_id, expected_count, 300, edition)
        if cached:
            return cached
        try:
            payload = self.app_detail(series_id)
        except TemporaryDetailError:
            cached = self.recent_ids(series_id, expected_count, fallback_age, edition)
            if cached:
                return cached
            # 只重新读取一次同一部剧的详情；拒绝访问及要求等待时不重试。
            time.sleep(0.6)
            payload = self.app_detail(series_id)
        data = payload.get("data") if isinstance(payload, dict) else None
        video_data = data.get("video_data") if isinstance(data, dict) else None
        rows = video_data.get("video_list") if isinstance(video_data, dict) else None
        if not isinstance(video_data, dict) or not matches_series(video_data, series_id):
            raise ValueError("官方详情与请求作品不一致")
        if any(group.get("has_more") not in (None, False, 0, "0", "false") for group in (data, video_data)):
            raise ValueError("官方详情仅返回部分分集")
        if not isinstance(rows, list) or not rows or len(rows) > 2000:
            raise ValueError("官方详情没有返回完整剧集列表")
        ordered = []
        indexed = isinstance(rows[0], dict) and "vid_index" in rows[0]
        if not indexed:
            edition = None
        for row in rows:
            if not isinstance(row, dict):
                raise ValueError("官方详情剧集结构无效")
            if not matches_series(row, series_id, required=False):
                raise ValueError("分集归属与请求作品不一致")
            if row.get("disable_play"):
                raise RuntimeError("目录包含暂停播放的剧集")
            if ("vid_index" in row) != indexed:
                raise ValueError("官方详情只返回了部分集序")
            try:
                video_id = require_id(row.get("vid") or row.get("video_id"))
            except (TypeError, ValueError) as error:
                raise ValueError("官方详情包含无效集号") from error
            index = episode_count(row.get("vid_index", len(ordered) + 1))
            if not index:
                raise ValueError("官方详情集数顺序无效")
            ordered.append((index, video_id))
        ordered.sort(key=lambda pair: pair[0])
        result = [video_id for unused, video_id in ordered]
        if len(result) != len(set(result)):
            raise ValueError("官方详情包含重复集号")
        if any(index != number for number, (index, _) in enumerate(ordered, 1)):
            raise ValueError("官方详情集数顺序不连续")
        declared = episode_count(video_data.get("episode_cnt"))
        if ((expected_count is not None and episode_count(expected_count) != len(result))
                or ("episode_cnt" in video_data and declared != len(result))):
            raise ValueError("官方详情集数发生变化，请重新进入详情")
        with self.episode_lock:
            self.episode_cache.pop(series_id, None)
            if episode_count(expected_count):
                self.episode_cache[series_id] = (time.monotonic(), tuple(result), edition)
                while len(self.episode_cache) > 32:
                    self.episode_cache.pop(next(iter(self.episode_cache)))
            self._save_episodes_locked()
        return result

    def legacy_playback(self, video_id, query):
        """保留原有六次以内的旧接口恢复，仅在新接口空响应或缺少会话时使用。"""
        body = {"biz_param": {"detail_page_version": 0, "device_level": 3, "disable_digg_stat": False, "need_all_video_definition": True, "need_mp4_align": False, "use_os_player": False, "use_server_dns": False, "video_platform": 1024}, "mixed_video_id_map": {"1004": [video_id]}}
        encoded_body = encode_json(body)
        for attempt in range(6):
            if attempt == 3 and self.playback_cookies:
                # 恢复身份后优先复测已验证的新接口，占用原第四次请求额度，
                # 避免只重试持续为空的旧接口，也不增加恢复次数。
                try:
                    return self.tab_playback(video_id, query)
                except EmptyResponse:
                    continue
            stamp = int(time.time() * 1000)
            query["_rticket"] = str(stamp)
            # 每个身份最多三次：签名主接口、签名备用、原请求兼容。
            # 只在 HTTP 200 空响应时继续；拒绝、超时和结构错误直接报告。
            policy = attempt % 3
            endpoint = PLAYBACK_ALTERNATE if policy == 1 else API
            headers = {"User-Agent": PLAY_UA, "Content-Type": "application/json; charset=UTF-8", "Accept": "application/json; charset=utf-8,application/x-protobuf"}
            encoded_query = urlencode(sorted(query.items()))
            if policy < 2:
                encoded_query, signature = sign_playback(query, encoded_body, stamp, query.get("device_id"), gorgon)
                headers.update(signature)
                headers["User-Agent"] = APP_UA.replace("/73532 ", "/71332 ", 1)
            try:
                raw = self.read(endpoint + PLAYBACK_PATH + "?" + encoded_query, "POST", encoded_body, headers, isolated=True)
                break
            except EmptyResponse:
                if attempt == 5:
                    raise
                if attempt == 2:
                    # 实测有匿名身份持续返回空内容；只恢复一次，并限制恢复频率。
                    # HTTP 拒绝、权限错误和格式错误不会进入这一分支。
                    with self.device_lock:
                        delay = min(30, max(0, self.last_identity_refresh + 30 - time.monotonic()))
                    if delay:
                        # 快速换剧不应在保护期内直接失败；等待剩余时间后
                        # 再恢复一次。等待时释放锁，让榜单等请求正常使用会话。
                        show_notice("正在恢复播放连接，请等待约 %d 秒" % min(30, int(delay) + 1))
                        time.sleep(delay)
                    with self.device_lock:
                        now = time.monotonic()
                        if now - self.last_identity_refresh >= 30:
                            self.last_identity_refresh = now
                            self.device = None
                        # 若其他调用已恢复过身份，直接复用，避免重复注册。
                    query.update(self.register())
                else:
                    time.sleep(0.4 * (attempt % 3 + 1))
        return raw

    def tab_playback(self, video_id, query):
        values = dict(query, video_id=video_id, video_id_type="0", device_level="1",
                      need_all_video_definition="1", need_mp4_align="0", use_os_player="0",
                      video_platform="1024", source="0", from_video_id="")
        # 同会话对照中旧签名返回空内容；新接口按最终查询和真实安装身份计算 Argus551。
        encoded, headers = sign_player(values, b"", int(time.time() * 1000))
        headers.update({"User-Agent": APP_UA.replace("/73532 ", "/71332 ", 1),
                        "Accept": "application/json; charset=utf-8,application/x-protobuf",
                        "Cookie": playback_cookie_header(self.playback_cookies)})
        raw = self.read(API + PLAYBACK_TAB_PATH + "?" + encoded, headers=headers, isolated=True)
        payload = json.loads(raw)
        if not isinstance(payload, dict) or str(payload.get("code", payload.get("Code", -1))) != "0":
            raise RuntimeError("红果播放接口拒绝了请求")
        data = payload.get("data")
        rows = data.get("video_model_data", data) if isinstance(data, dict) else None
        entry = rows.get(video_id) if isinstance(rows, dict) else None
        model = entry.get("video_model") if isinstance(entry, dict) else None
        if isinstance(model, str):
            model = json.loads(model)
        # 只接受当前分集编号对应的模型，不能把其它集的首条结果拿来播放。
        if not isinstance(model, dict):
            raise ValueError("播放响应缺少当前集的视频信息")
        return encode_json({"code": 0, "data": {video_id: {"video_model": model}}})

    def reference_video_tab_options(self, video_id, device):
        """按真果鉴和 guoapp 的 7.3.9.32 video_tab GET 取当前集模型。

        这条路线只在 v25 发布包启用，使用当前匿名注册身份和本机 Argus/Ladon
        签名。查询顺序与签名覆盖的最终字符串保持一致，避免把其它分集模型当成目标集。
        """
        values = {
            "iid": device["iid"],
            "device_id": device["device_id"],
            "ac": "wifi",
            "channel": "update_64",
            "aid": "8662",
            "app_name": "novelread",
            "version_code": "73932",
            "version_name": "7.3.9.32",
            "device_platform": "android",
            "os": "android",
            "ssmix": "a",
            "device_type": "25053RT47C",
            "device_brand": "Redmi",
            "language": "zh",
            "os_api": "36",
            "os_version": "16",
            "manifest_version_code": "73932",
            "resolution": "1280*2772",
            "dpi": "520",
            "update_version_code": "73932",
            "host_abi": "arm64-v8a",
            "dragon_device_type": "phone",
            "pv_player": "73932",
            "compliance_status": "0",
            "need_personal_recommend": "1",
            "player_so_load": "1",
            "is_android_pad_screen": "0",
        }
        # 保持注册返回值的字段顺序。cdid 是在设备字段之后追加的。
        values.update(device)
        values.update(video_id=video_id, video_id_type="0", device_level="1",
                      need_all_video_definition="1", need_mp4_align="0",
                      use_os_player="0", video_platform="1024", source="0",
                      from_video_id="")
        stamp = int(time.time() * 1000)
        for offset in range(1024):
            values["_rticket"] = str(stamp + offset)
            query = urlencode(values, quote_via=quote)
            if (sg_branch(query, b"", stamp // 1000)[0] & 15) % 3 == 0:
                break
        else:
            raise ValueError("参考 video_tab 请求生成失败")
        headers = player_headers(query, b"", "")
        headers.update({
            "User-Agent": PLAY_UA,
            "Sdk-Version": "2",
            "X-Xs-From-Web": "0",
            "Accept": "application/json; charset=utf-8,application/x-protobuf",
            "Cookie": playback_cookie_header(self.playback_cookies),
        })
        raw = self.read(API + PLAYBACK_TAB_PATH + "?" + query, headers=headers, isolated=True)
        return self._model_options_from_raw(raw, video_id)

    def _model_options_from_raw(self, raw, video_id):
        payload = json.loads(raw)
        if not isinstance(payload, dict):
            raise ValueError("播放响应结构无效")
        base = payload.get("BaseResp")
        if base is None:
            base = {}
        if not isinstance(base, dict):
            raise ValueError("播放状态结构无效")
        if (str(payload.get("code", payload.get("Code", 0))) != "0"
                or str(base.get("StatusCode", 0)) != "0"):
            raise RuntimeError("红果播放接口拒绝了请求")
        # 返回格式不固定：可能直接按集号索引，也可能带视频列表和内容分类两层。
        entries = payload.get("data")
        for wrapper in ("video_model_data", "1004"):
            if isinstance(entries, dict) and entries.get(wrapper) is not None:
                entries = entries[wrapper]
        entry = entries.get(video_id) if isinstance(entries, dict) else None
        model = entry.get("video_model") if isinstance(entry, dict) else None
        # 新协议可能返回其它分集或字符串模型；只接受本次目标，不能用首条替代。
        if isinstance(model, str):
            model = json.loads(model)
        try:
            return self.model_options(model)
        except EmptyResponse as error:
            raise EmptyResponse(origin="format") from error

    def options(self, video_id):
        """沿用同一身份，按 v25 参考 GET、移动端 POST、恢复 GET 顺序取源。"""
        video_id = require_id(video_id)
        try:
            device = self.register()
        except EmptyResponse as error:
            raise EmptyResponse(origin="setup") from error
        routes = ((MOBILE_ENDPOINT, False), (MOBILE_ALTERNATE_ENDPOINT, False))
        if REFERENCE_VIDEO_TAB_FALLBACK:
            routes += (("reference-video-tab", False),)
        routes += ((MOBILE_RECOVERY_ENDPOINT, True),)
        for endpoint, recovery in routes:
            if endpoint == "reference-video-tab":
                try:
                    return self.reference_video_tab_options(video_id, device)
                except PlaybackBackoff:
                    raise
                except EmptyResponse:
                    # 参考 GET 空响应时继续当前 v5 GET，仍限制在同一次匿名会话内。
                    continue
                except (RuntimeError, ValueError, requests.RequestException):
                    # 参考路线的业务格式变化不应阻断原有恢复 GET。
                    continue
            query, body, headers = mobile_request(video_id, device, int(time.time() * 1000), recovery=recovery)
            try:
                raw = self.read(endpoint + "?" + query, "GET" if recovery else "POST", body, headers, isolated=True)
                break
            except EmptyResponse:
                # 仅无等待指示的空响应可回退；拒绝、超时和坏模型直接报告。
                # 切集、换剧不重新注册，避免原本有效的同一会话被主动丢弃。
                if recovery:
                    raise EmptyResponse(origin="routes")
        return self._model_options_from_raw(raw, video_id)

    def legacy_options(self, video_id):
        """旧协议只留作离线回归；正式播放不再回退到已复现失效的接口。"""
        video_id = require_id(video_id)
        query = app_query("71332")
        query.update(self.register())
        query.update(_rticket=str(int(time.time() * 1000)), dragon_device_type="phone", host_abi="arm64-v8a", is_android_pad_screen="0", need_personal_recommend="1", player_so_load="1", pv_player="71332", compliance_status="0")
        raw = None
        if self.playback_cookies:
            try:
                raw = self.tab_playback(video_id, query)
            except EmptyResponse:
                # 仅空响应允许旧接口回退；拒绝、超时、错集和坏模型直接报告。
                pass
        if raw is None:
            raw = self.legacy_playback(video_id, query)
        envelope = json.loads(raw)
        if str(envelope.get("code", "0")) != "0":
            raise RuntimeError("红果播放接口拒绝了请求")
        container = envelope.get("data", {})
        model = container.get(video_id, container).get("video_model")
        if isinstance(model, str):
            model = json.loads(model)
        return self.model_options(model)

    def model_options(self, model):
        """各代协议共用编码与密钥解析，换接口不得放宽媒体格式检查。"""
        if not isinstance(model, dict):
            raise ValueError("播放响应缺少视频信息")
        rows = video_rows(model)
        result = video_options(rows)
        # 正常集不增加请求；只有全档不兼容且接口提供后备模型时尝试一次。
        if not result and rows and all(video_codec(row) in ("bytevc2", "bvc2") for row in rows) and model.get("fallback_api"):
            compatible = self.compatible_model(model)
            result = video_options(video_rows(compatible))
            for option in result:
                option["compatible_model"] = True
        if not result:
            raise ValueError("没有取得本插件支持的视频格式")
        # 优先常见编码的 720P，控制旧电视的带宽和解码负担。
        return sorted(result, key=lambda item: (item["codec"] in ("bytevc1", "hevc", "h265"), abs(item["height"] - 720)))

    def compatible_model(self, original):
        target = compatible_model_url(original)
        payload = json.loads(self.read(target, headers={"User-Agent": APP_UA.replace("/73532 ", "/71332 ", 1),
                                                       "Accept": "application/json; charset=utf-8"}, isolated=True))
        if not isinstance(payload, dict) or str(payload.get("code", payload.get("Code", 0))) != "0":
            raise ValueError("兼容接口未返回有效结果")
        info = payload.get("video_info")
        if not isinstance(info, dict) or str(info.get("code", info.get("Code", 0))) != "0":
            raise ValueError("兼容接口未返回有效视频信息")
        model = info.get("data")
        # 模型状态不是接口业务码；本轮实际可读模型的 status 为 10。
        if not isinstance(model, dict) or model.get("video_id") != original.get("video_id") or str(model.get("status", 0)) not in ("0", "10"):
            raise ValueError("兼容视频与当前集不一致或不可用")
        return normalize_compatible_model(model)

    def rank(self, rank_id, cursor=None):
        if rank_id not in APP_RANKS.values():
            raise ValueError("榜单标识无效")
        cursor = cursor or {"offset": 0, "session": ""}
        query = app_query()
        query.update(self.register())
        query.update(tab_type="26" if cursor["offset"] == 0 else "18", client_req_type="2", client_template="2", background_selected_items="", category_id="0", limit="20", cell_sub_id="0", gender="2", cell_id="7470092475068071998", selected_items="all", sub_selected_items=rank_id, panel_selected_items="", offset=str(cursor["offset"]), session_id=cursor["session"], filter_ids="", unlimited_selector_change_type="0")
        payload = json.loads(self.read(API + "/reading/bookapi/bookmall/cell/change/v?" + urlencode(sorted(query.items())), headers={"User-Agent": APP_UA}))
        if not isinstance(payload, dict) or str(payload.get("code")) != "0":
            raise RuntimeError("榜单接口未确认成功，请稍后重试")
        data = payload.get("data")
        view = data.get("cell_view") if isinstance(data, dict) else None
        if not isinstance(view, dict) or not isinstance(view.get("cell_data"), list):
            raise ValueError("榜单数据暂不可用，请稍后重试")
        # 首屏必须确认服务器确实选中了所请求榜单，防止接口退回默认榜。
        if cursor["offset"] == 0:
            selector = view.get("cell_selector") or {}
            outer = (selector.get("outer_row") or {}).get("items", [])
            selected = [row for row in outer if row.get("selector_item_id") == "all" and row.get("is_selected")]
            children = ((selected[0].get("sub_cell_selector") or {}).get("outer_row") or {}).get("items", []) if selected else []
            if not any(row.get("selector_item_id") == rank_id and row.get("is_selected") for row in children):
                raise ValueError("上游未返回所选榜单，未使用其他榜单替代")
        rows = []
        for cell in view["cell_data"]:
            if not isinstance(cell, dict):
                continue
            videos = cell.get("video_data", [])
            if isinstance(videos, dict):
                videos = [videos]
            if not isinstance(videos, list):
                continue
            for row in videos:
                if isinstance(row, dict) and not row.get("disable_play") and isinstance(row.get("episode_cnt"), int) and row["episode_cnt"] > 0:
                    rows.append(dict(row, episode_right_text="共 %d 集" % row["episode_cnt"]))
        items = cards(rows)
        offset = view.get("next_offset", data.get("next_offset", cursor["offset"]))
        session = view.get("session_id", data.get("session_id", cursor["session"]))
        more = view.get("has_more", data.get("has_more", False))
        if type(offset) is not int or not 0 <= offset <= 100000 or not isinstance(session, str) or len(session) > 12000:
            raise ValueError("榜单分页参数无效")
        # 游标来自服务器，不能以作品数量计算；停滞或空页停止翻页。
        return items, {"offset": offset, "session": session}, bool(more and items and offset > cursor["offset"])


def decode_content_key(value):
    if not isinstance(value, str) or len(value) > 1024:
        raise ValueError("视频密钥参数无效")
    raw = base64.b64decode(value + "=" * (-len(value) % 4), validate=True)
    if len(raw) < 3:
        raise ValueError("视频密钥数据过短")
    tag_size = (raw[0] ^ raw[1] ^ raw[2]) - 48
    size = len(raw) - tag_size - 1
    if tag_size < 1 or size < 33 or size >= len(raw):
        raise ValueError("视频密钥结构无效")
    seed = raw[-tag_size - 2] ^ raw[-tag_size - 1]
    tag = bytes(value ^ seed for value in raw[-tag_size:])
    if tag in (b"app_v2", b"web_v2"):
        raise ValueError("暂不支持该视频密钥格式")
    previous, decoded = [250, 85], bytearray()
    for index in range(size):
        current = raw[index + 1]
        decoded.append(((previous[index % 2] ^ current) - 21 - bin(index).count("1")) & 255)
        previous[index % 2] = current
    if size - int(chr(decoded[0]), 36) - 1 != 32:
        raise ValueError("视频密钥长度无效")
    key = bytes.fromhex(decoded[1:33].decode("ascii"))
    if len(key) != 16:
        raise ValueError("视频密钥长度无效")
    return key


def router_data(raw):
    text = raw.decode("utf-8")
    match = re.search(r"(?:window\.)?_ROUTER_DATA\s*=\s*", text)
    if not match:
        raise ValueError("网页数据结构已变化")
    result, unused = json.JSONDecoder().raw_decode(text[match.end():])
    return result


def find_value(value, name):
    # 迭代查找，避免外部 JSON 的深层嵌套耗尽递归栈。
    pending = [value]
    for unused in range(20000):
        if not pending:
            return None
        current = pending.pop()
        if isinstance(current, dict):
            if name in current:
                return current[name]
            pending.extend(current.values())
        elif isinstance(current, list):
            pending.extend(current)
    raise ValueError("网页数据结构过于复杂")


def card(row):
    row = row.get("video_data", row)
    identifier = require_id(row.get("series_id_str") or row.get("series_id") or row.get("seriesId") or row.get("book_id") or row.get("id"))
    title = str(row.get("series_title") or row.get("series_name") or row.get("title") or "未命名短剧")[:200]
    cover = str(row.get("series_cover") or row.get("cover") or row.get("cover_url") or "")
    if not cover.startswith("https://"):
        cover = ""
    return {"vod_id": identifier, "vod_name": title, "vod_pic": cover, "vod_remarks": str(row.get("episode_right_text") or row.get("heatText") or ""), "vod_content": str(row.get("series_intro") or row.get("video_desc") or row.get("description") or "")[:5000]}


def cards(rows):
    result, seen = [], set()
    for row in rows[:1000]:
        if not isinstance(row, dict):
            continue
        try:
            value = card(row)
        except (ValueError, TypeError):
            continue
        if value["vod_id"] not in seen:
            result.append(value)
            seen.add(value["vod_id"])
    return result


def season_text(match):
    number = match[1]
    if number.isdigit() and 0 < int(number) < 100:
        tens, units = divmod(int(number), 10)
        digits = "零一二三四五六七八九"
        number = (digits[tens] if tens > 1 else "") + ("十" if tens else "") + (digits[units] if units else "")
    return "第" + number + "季"


def search_text(text):
    text = unicodedata.normalize("NFKC", text).casefold()
    # 只统一片名末尾的季数，保留片名中的其他数字和原始显示名称。
    return re.sub(r"\s*第\s*([一二三四五六七八九十百零0-9]{1,5})\s*季$", season_text, text) if "季" in text else text


def near_title(a, b):
    return (4 <= len(a) == len(b) and re.fullmatch(r"[\u4e00-\u9fff]+", a)
            and sum(x != y for x, y in zip(a, b)) == 1)


def matching_search_rows(rows, query):
    # 官网在无匹配时可能返回推荐流；只展示名称、简介或分类能匹配的作品。
    query = search_text(query)
    tokens = query.split()
    season = SEASON.search(query)
    result = []
    for row in rows:
        data = row.get("video_data") if isinstance(row, dict) else None
        if not isinstance(data, dict) or data.get("disable_play") or data.get("reservationOnly"):
            continue
        title = data.get("series_title") or data.get("series_name") or data.get("title") or ""
        if season and season[0] not in search_text(str(title)):
            continue
        categories = data.get("category_list") or []
        names = [category.get("name", "") for category in categories if isinstance(category, dict)] if isinstance(categories, list) else []
        fields = [data.get(field) for field in ("series_title", "series_name", "title", "series_intro")] + names
        text = " ".join(search_text(value) for value in fields if isinstance(value, str))
        if all(token in text for token in tokens):
            result.append(row)
    return result


def catalog_items(raw, path):
    """只读官网首页、公开分类或新榜首屏，不把推荐直接当成搜索结果。"""
    tree = router_data(raw)
    if path == "/":
        sections = find_value(tree, "homeSections")
        if not isinstance(sections, list):
            return
        rows = [row for section in sections[:12] if isinstance(section, dict)
                and isinstance(section.get("video_list"), list) for row in section["video_list"][:100]]
    elif path in NEW_PAGES:
        content = find_value(tree, "content")
        if (find_value(tree, "rankKey") != NEW_PAGES[path] or not isinstance(content, dict)
                or not content.get("isSuccess") or not isinstance(content.get("pagination"), dict)
                or content["pagination"].get("pageNum") != 1):
            return
        rows = content.get("rankList")
    else:
        rows = find_value(tree, "recommendList")
    yield from catalog_rows(rows)


def catalog_rows(rows):
    if not isinstance(rows, list):
        return
    for row in rows[:300]:
        if not isinstance(row, dict) or row.get("disable_play") or row.get("reservationOnly"):
            continue
        count = row.get("episode_cnt", row.get("episodeCount", 1))
        if type(count) is not int or count <= 0 or "预约" in str(row.get("episode_right_text", "")):
            continue
        if not (row.get("series_name") or row.get("series_title") or row.get("title")):
            continue
        try:
            item = card(row)
        except (ValueError, TypeError, AttributeError):
            continue
        labels = []
        for field in ("tags", "category_list"):
            values = row.get(field)
            for tag in values[:30] if isinstance(values, list) else ():
                name = tag.get("name") if isinstance(tag, dict) else tag
                if isinstance(name, str):
                    labels.append(name[:50])
        yield item, " ".join(labels)


def related_rows(tree, raw):
    """详情中的关联作品可能直接返回，也可能在页面末尾以 HTML 编码的 JSON 补发。"""
    if b"relatedDramas" not in raw:
        return []
    loader = tree.get("loaderData") if isinstance(tree, dict) else None
    detail = loader.get("detail_page") if isinstance(loader, dict) else None
    initial = detail.get("recommendations") if isinstance(detail, dict) else None
    if isinstance(initial, dict) and initial.get("isSuccess") is True and initial.get("relatedDramas"):
        return initial["relatedDramas"]
    for match in re.finditer(rb"""<script\b[^>]{0,512}?\bdata-fn-args=(['"])(.*?)\1""", raw, re.S):
        data = match[2]
        if len(data) > 512 * 1024 or b"relatedDramas" not in data:
            continue
        try:
            args = json.loads(html.unescape(data.decode("utf-8")))
        except (ValueError, RecursionError):
            continue
        if (isinstance(args, list) and len(args) == 3 and args[:2] == ["detail_page", "recommendations"]
                and isinstance(args[2], dict) and args[2].get("isSuccess") is True):
            return args[2].get("relatedDramas")
    return []


class SearchCatalog:
    """本机浏览的片单。落盘仅保留作品编号、剧名、简介片段和分类。"""
    def __init__(self, lists):
        self.lock = threading.Lock()
        self.entries = {}
        self.pages = {}
        self.retry_at = 0
        self.blocked_until = 0
        self.refresh_at = {}
        self.lists = lists
        for row in lists.read("catalog-v1.json")[-2000:]:
            if not isinstance(row, list) or len(row) != 4 or not all(isinstance(s, str) for s in row):
                continue
            identifier, name, intro, labels = row
            if not re.fullmatch(r"[1-9][0-9]{0,24}", identifier) or not name:
                continue
            item = {"vod_id": identifier, "vod_name": name[:200], "vod_pic": "",
                    "vod_remarks": "", "vod_content": intro[:240]}
            self.entries[identifier] = (item, labels[:120])

    def remember(self, items, keywords=None):
        with self.lock:
            changed = False
            for item in items:
                if not item.get("vod_name") or not item.get("vod_id"):
                    continue
                identifier = item["vod_id"]
                clean = {k: item[k] for k in ("vod_id", "vod_name", "vod_pic", "vod_remarks", "vod_content") if k in item}
                old, tags = self.entries.pop(identifier, ({}, ""))
                if not clean.get("vod_content"):
                    clean["vod_content"] = old.get("vod_content", "")
                labels = (keywords or {}).get(identifier) or tags
                self.entries[identifier] = (clean, labels)
                changed |= (old.get("vod_name") != clean["vod_name"] or tags[:120] != labels[:120]
                            or old.get("vod_content", "")[:240] != clean["vod_content"][:240])
                if len(self.entries) > 2000:
                    self.entries.pop(next(iter(self.entries)))
            if changed and self.lists.folder:
                self.lists.write("catalog-v1.json", [
                    [key, value["vod_name"][:200], value["vod_content"][:240], tags[:120]]
                    for key, (value, tags) in self.entries.items()])

    def wait(self, seconds):
        with self.lock:
            self.blocked_until = max(self.blocked_until, time.monotonic() + seconds)
            self.retry_at = max(self.retry_at, self.blocked_until)

    def remember_related(self, tree, raw):
        rows = list(catalog_rows(related_rows(tree, raw)))
        if rows:
            self.remember([item for item, _ in rows], {item["vod_id"]: tags for item, tags in rows})

    def lookup(self, identifier):
        with self.lock:
            entry = self.entries.get(identifier)
            return dict(entry[0]) if entry else None

    def load_public(self, client, paths, deadline):
        """只查公开的作品卡片。按来源分别冷却，不占用用户浏览榜单时的分页游标。"""
        items, labels = {}, {}
        for path in paths:
            now = time.monotonic()
            with self.lock:
                if now >= deadline or now < self.blocked_until:
                    break
                if now < self.refresh_at.get(path, 0):
                    continue
                self.refresh_at[path] = now + 30
                if len(self.refresh_at) > 48:
                    self.refresh_at.pop(next(iter(self.refresh_at)))
            try:
                raw = client.read(WEB + path, catalog_lookup=True)
                if path.startswith("/detail?series_id="):
                    tree = router_data(raw)
                    series = find_value(tree, "seriesDetail")
                    if not isinstance(series, dict) or card(series)["vod_id"] != path.split("=")[1]:
                        continue
                    rows = catalog_rows(related_rows(tree, raw))
                else:
                    rows = catalog_items(raw, path)
                for item, tags in rows:
                    key = item["vod_id"]
                    items[key] = item
                    if tags:
                        labels[key] = tags
                with self.lock:
                    self.refresh_at[path] = time.monotonic() + (600 if path in CATALOG_PAGES else 180)
            except PlaybackBackoff as error:
                self.wait(error.seconds)
                break
            except (requests.RequestException, RuntimeError):
                with self.lock:
                    self.blocked_until = max(self.blocked_until, time.monotonic() + 30)
                break
            except (ValueError, RecursionError):
                continue
        if items:
            self.remember(items.values(), labels)

    def related_id(self, query):
        base = SEASON.sub("", query)
        candidate = None
        with self.lock:
            entries = list(self.entries.values())
        for item, _ in reversed(entries):
            other = SEASON.sub("", search_text(item["vod_name"]))
            if base and base == other:
                return item["vod_id"]
            if candidate is None and near_title(base, other):
                candidate = item["vod_id"]
        return candidate

    def supplement(self, client, key, online_empty=False, followup=False):
        """只检查一部可能的前作，最终仍按返回的实际标题匹配。"""
        now = time.monotonic()
        query = search_text(key)
        season = SEASON.search(query)
        if now < self.blocked_until or (followup and not season):
            return
        deadline = now + 3
        # 指定季数时优先用已浏览的前作，再分步查首页、分类，找到即停。
        groups = [(), CATALOG_PAGES[:1], CATALOG_PAGES[1:]] if season else [()]
        if not season and not online_empty:
            groups.append(CATALOG_PAGES)
        for paths in groups:
            if paths:
                self.load_public(client, paths, deadline)
            if self.has_match(key):
                return
            candidate = self.related_id(query)
            if candidate:
                self.load_public(client, ["/detail?series_id=" + require_id(candidate)], deadline)
                if self.has_match(key):
                    return
                break
        self.load_public(client, NEW_PAGES, deadline)

    def has_match(self, key):
        result = self.match(key)
        return bool(result and result[0] and not result[1])

    def match(self, key):
        with self.lock:
            entries = list(self.entries.values())
        if not entries:
            return None
        query = search_text(key)
        season = SEASON.search(query)
        tokens = query.split()
        exact, titles, secondary, similar = [], [], [], []
        for item, tags in entries:
            name = search_text(item["vod_name"])
            if name == query:
                exact.append(item)
            elif all(token in name for token in tokens):
                titles.append(item)
            elif not season or name.endswith(season[0]):
                text = name + " " + search_text(tags + " " + item.get("vod_content", ""))
                if all(token in text for token in tokens):
                    secondary.append(item)
                elif near_title(query, name):
                    similar.append(dict(item, vod_remarks="相近剧名"))
        matched = exact + titles + secondary
        return matched or similar[:3], bool(similar and not matched)

    def page(self, key, page, online_empty=False):
        if page == 1:
            result = self.match(key)
            if result is None or (online_empty and not result[0]):
                return None
            items, similar = result
            message = "在线搜索未匹配，" if online_empty else "全站搜索暂不可用，"
            message += ("当前片单未找到匹配作品" if not items else
                        "当前片单仅找到相近剧名" if similar else "以下来自当前片单")
            snapshot = items, message
            with self.lock:
                self.pages[key] = snapshot
                if len(self.pages) > 3:
                    self.pages.pop(next(iter(self.pages)))
        else:
            with self.lock:
                snapshot = self.pages.get(key)
            if snapshot is None:
                return None
        items, message = snapshot
        start = (page - 1) * 20
        if page == 1:
            show_notice(message)
        return {"list": items[start:start + 20], "page": page, "pagecount": max(1, (len(items) + 19) // 20),
                "limit": 20, "total": len(items), "msg": message}


def boxes(data, start=0, end=None):
    end = len(data) if end is None else end
    if not 0 <= start <= end <= len(data):
        raise ValueError("MP4 区间越界")
    result = []
    while start < end:
        if end - start < 8:
            raise ValueError("MP4 结构被截断")
        size, kind = struct.unpack_from(">I4s", data, start)
        header = 8
        if size == 1:
            if end - start < 16:
                raise ValueError("MP4 扩展长度被截断")
            size = struct.unpack_from(">Q", data, start + 8)[0]
            header = 16
        elif size == 0:
            size = end - start
        if size < header or start + size > end:
            raise ValueError("MP4 结构长度无效")
        result.append((start, start + header, start + size, kind))
        if len(result) > 20000:
            raise ValueError("MP4 结构数量过多")
        start += size
    return result


def child(data, parent, kind):
    return next((box for box in boxes(data, parent[1], parent[2]) if box[3] == kind), None)


def table(data, box, prefix, width):
    if box is None or box[1] + prefix > box[2]:
        raise ValueError("MP4 缺少必要的样本表")
    count = struct.unpack_from(">I", data, box[1] + prefix - 4)[0]
    if count > 200000 or box[1] + prefix + count * width != box[2]:
        raise ValueError("MP4 样本表长度或数量无效")
    return count, box[1] + prefix


def media_index(moov, total, media_ranges):
    """建立样本索引并修正元数据，保留全部文件偏移以支持拖动。"""
    data, samples = bytearray(moov), []
    root = boxes(data)
    if len(root) != 1 or root[0][3] != b"moov":
        raise ValueError("视频缺少完整的 moov")
    for track in boxes(data, root[0][1], root[0][2]):
        if track[3] != b"trak":
            continue
        parent = track
        for name in (b"mdia", b"minf", b"stbl"):
            parent = child(data, parent, name)
            if parent is None:
                raise ValueError("视频轨道结构不完整")
        senc = child(data, parent, b"senc")
        if senc is None:
            continue
        stsz = child(data, parent, b"stsz")
        if stsz is None or stsz[1] + 12 > stsz[2]:
            raise ValueError("视频缺少样本长度")
        fixed_size, count = struct.unpack_from(">II", data, stsz[1] + 4)
        if not 0 < count <= 200000:
            raise ValueError("视频样本数量无效")
        if fixed_size:
            if stsz[1] + 12 != stsz[2]:
                raise ValueError("定长样本表结构无效")
            sizes = [fixed_size] * count
        else:
            unused, cursor = table(data, stsz, 12, 4)
            sizes = list(struct.unpack_from(">%dI" % count, data, cursor))
        chunk_box = child(data, parent, b"stco") or child(data, parent, b"co64")
        width = 8 if chunk_box and chunk_box[3] == b"co64" else 4
        chunk_count, cursor = table(data, chunk_box, 8, width)
        offsets = struct.unpack_from(">%d%s" % (chunk_count, "Q" if width == 8 else "I"), data, cursor)
        stsc = child(data, parent, b"stsc")
        entry_count, cursor = table(data, stsc, 8, 12)
        entries = [struct.unpack_from(">III", data, cursor + index * 12) for index in range(entry_count)]
        if not entries or entries[0][0] != 1 or any(entry[1] == 0 or entry[2] != 1 for entry in entries) or any(entries[index][0] >= entries[index + 1][0] for index in range(len(entries) - 1)):
            raise ValueError("视频分块表不受支持")
        if senc[1] + 8 > senc[2]:
            raise ValueError("视频加密信息被截断")
        flags, encrypted_count = struct.unpack_from(">II", data, senc[1])
        iv_size = (senc[2] - senc[1] - 8) // count
        if flags != 0 or encrypted_count != count or iv_size not in (8, 16) or senc[1] + 8 + count * iv_size != senc[2]:
            raise ValueError("暂不支持该视频的加密分块格式")
        position, entry_index = 0, 0
        for chunk, offset in enumerate(offsets, 1):
            while entry_index + 1 < len(entries) and entries[entry_index + 1][0] <= chunk:
                entry_index += 1
            for unused in range(entries[entry_index][1]):
                if position >= count:
                    raise ValueError("视频分块与样本数量不一致")
                size = sizes[position]
                if size <= 0 or offset + size > total or not any(left <= offset and offset + size <= right for left, right in media_ranges):
                    raise ValueError("视频样本超出媒体区间")
                iv_start = senc[1] + 8 + position * iv_size
                samples.append((offset, offset + size, bytes(data[iv_start:iv_start + iv_size])))
                offset += size
                position += 1
        if position != count:
            raise ValueError("视频样本索引不完整")
        stsd = child(data, parent, b"stsd")
        if stsd is None or stsd[1] + 8 > stsd[2]:
            raise ValueError("视频缺少编码信息")
        descriptions = boxes(data, stsd[1] + 8, stsd[2])
        if len(descriptions) != 1:
            raise ValueError("暂不支持多种编码的轨道")
        entry = descriptions[0]
        if entry[3] not in (b"encv", b"enca"):
            raise ValueError("加密样本与编码描述不一致")
        header_size = 78 if entry[3] == b"encv" else 28
        parts = boxes(data, entry[1] + header_size, entry[2])
        protection = next((part for part in parts if part[3] == b"sinf"), None)
        original = child(data, protection, b"frma") if protection else None
        if original is None or original[2] - original[1] != 4:
            raise ValueError("视频缺少原始编码标识")
        codec = bytes(data[original[1]:original[2]])
        if codec not in (b"avc1", b"hvc1", b"hev1", b"mp4a"):
            raise ValueError("暂不支持该视频编码")
        data[entry[0] + 4:entry[0] + 8] = codec
        # 用等长空盒替换保护描述，避免破坏 stco/co64 的绝对偏移。
        for box in (protection, senc, child(data, parent, b"saiz"), child(data, parent, b"saio")):
            if box:
                data[box[0] + 4:box[0] + 8] = b"free"
                data[box[1]:box[2]] = b"\x00" * (box[2] - box[1])
    samples.sort(key=lambda item: item[0])
    if not samples or any(samples[index][1] > samples[index + 1][0] for index in range(len(samples) - 1)):
        raise ValueError("视频样本缺失或相互重叠")
    return bytes(data), samples


def decrypt_part(data, offset, samples, starts, key):
    output = bytearray(data)
    end = offset + len(data)
    index = max(0, bisect.bisect_right(starts, offset) - 1)
    while index < len(samples) and samples[index][0] < end:
        start, stop, iv = samples[index]
        left, right = max(offset, start), min(end, stop)
        if left < right:
            skipped = left - start
            counter = int.from_bytes(iv.ljust(16, b"\x00"), "big") + skipped // 16
            cipher = AES.new(key, AES.MODE_CTR, nonce=b"", initial_value=counter)
            cipher.decrypt(b"\x00" * (skipped % 16))
            output[left - offset:right - offset] = cipher.decrypt(data[left - offset:right - offset])
        index += 1
    return bytes(output)


def video_rows(model):
    rows = model.get("video_list", [])
    if isinstance(rows, dict):
        rows = list(rows.values())
    if not isinstance(rows, list) or len(rows) > 128 or any(not isinstance(row, dict) for row in rows):
        raise ValueError("视频格式列表无效")
    return rows


def video_codec(row):
    meta = row.get("video_meta") or {}
    if not isinstance(meta, dict):
        raise ValueError("视频格式元数据无效")
    return str(row.get("codec_type") or meta.get("codec_type") or "").lower()


def video_options(rows):
    result = []
    for row in rows:
        codec = video_codec(row)
        if codec in ("bytevc2", "bvc2"):
            continue
        urls = media_addresses(row)
        if not urls:
            continue
        meta = row.get("video_meta") or {}
        encryption = row.get("encrypt_info") or {}
        key = decode_content_key(encryption["spade_a"]) if encryption.get("spade_a") else None
        definition = str(row.get("quality_desc") or row.get("definition") or meta.get("definition") or "")
        match = re.search(r"\d{3,4}", definition)
        height = int(match.group()) if match else int(row.get("vheight") or meta.get("vheight") or 0)
        result.append(dict(url=urls[0], backup_urls=urls[1:], key=key, codec=codec, height=height))
    return result


def validate_model_url(value):
    # 目前仅验证这一固定后备接口，不把响应中的任意链接交给网络层。
    if not isinstance(value, str) or len(value) > 16384 or any(ord(c) <= 32 or ord(c) == 127 for c in value):
        raise ValueError("兼容模型地址无效")
    parsed = urlparse(value)
    if (parsed.scheme != "https" or parsed.hostname != "vas-lf-x.snssdk.com" or parsed.username or parsed.password
            or parsed.port not in (None, 443) or parsed.fragment or parsed.params
            or not re.fullmatch(r"/video/fplay/1/[A-Za-z0-9_-]{1,128}/[A-Za-z0-9_-]{1,128}", parsed.path)):
        raise ValueError("兼容模型地址不在允许范围内")
    return parsed


def compatible_model_url(model):
    value = model.get("fallback_api")
    for unused in range(6):
        if isinstance(value, dict):
            value = value.get("fallback_api")
        elif isinstance(value, list) and value:
            value = value[0]
        elif isinstance(value, str) and len(value) <= 16384 and value[:1] in ("{", "["):
            value = json.loads(value)
        else:
            break
    parsed = validate_model_url(value)
    identifier = model.get("video_id")
    if not isinstance(identifier, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", identifier) or parsed.path.rsplit("/", 1)[-1] != identifier:
        raise ValueError("兼容模型地址与当前集不一致")
    pairs = [(key, val) for key, val in parse_qsl(parsed.query, keep_blank_values=True, max_num_fields=128)
             if key not in ("codec_type", "force_codec")]
    return parsed._replace(query=urlencode(pairs + [("codec_type", "1"), ("force_codec", "h265")])).geturl()


def decode_model_address(value, seed):
    """解析后备接口的地址封装，派生参数来自本次响应，不持久化。"""
    if not isinstance(value, str) or not 1 <= len(value) <= 16384:
        raise ValueError("兼容视频地址长度无效")
    if value.startswith("https://"):
        address = value
    else:
        raw = base64.b64decode(value + "=" * (-len(value) % 4), validate=True)
        if raw[:1] == b"\xa8":
            if not isinstance(seed, bytes) or len(seed) != 32 or len(raw) < 20 or raw[2:4] != b"\1\0" or (len(raw) - 4) % 16:
                raise ValueError("兼容视频地址封装无效")
            derived = device_key(seed)
            plain = AES.new(derived[:16], AES.MODE_CBC, derived[16:32]).decrypt(raw[4:])
            address = unpad(plain, 16).rstrip(b"\0").decode("utf-8")
        else:
            address = raw.decode("utf-8")
    if any(ord(c) <= 32 or ord(c) == 127 for c in address):
        raise ValueError("兼容视频地址含非法字符")
    return valid_media_url(address)


def normalize_compatible_model(model):
    seed_text = model.get("key_seed", "")
    if not isinstance(seed_text, str) or len(seed_text) > 128:
        raise ValueError("兼容视频地址参数无效")
    seed = base64.b64decode(seed_text, validate=True) if seed_text else b""
    if seed and len(seed) != 32:
        raise ValueError("兼容视频地址参数长度无效")
    normalized = []
    for row in video_rows(model):
        codec = video_codec(row)
        if codec not in ("h264", "avc", "h265", "hevc", "bytevc1"):
            continue
        addresses = []
        for field in ("main_url", "backup_url_1", "backup_url"):
            if not row.get(field):
                continue
            try:
                address = decode_model_address(row[field], seed)
            except (ValueError, UnicodeError):
                continue
            if address not in addresses:
                addresses.append(address)
        if not addresses:
            continue
        spade = row.get("spade_a")
        # 加密媒体不能因缺少密钥被误当作明文送给播放器。
        if not spade and str(row.get("encrypt", 0)).lower() not in ("0", "false", ""):
            continue
        try:
            if spade:
                decode_content_key(spade)
            height = int(row.get("vheight") or row.get("height") or 0)
            if not 0 <= height <= 16384:
                continue
        except (ValueError, TypeError):
            continue
        normalized.append(dict(row, main_url=addresses[0], backup_url=None, backup_url_list=addresses[1:],
                               encrypt_info={"spade_a": spade} if spade else {}, vheight=height))
    return dict(model, video_list=normalized)


def media_addresses(row):
    """仅收集同一个视频格式下的地址，最多保留主地址和两个备用。"""
    backups = row.get("backup_url_list")
    candidates = [row.get("main_url"), row.get("backup_url")]
    if isinstance(backups, list):
        candidates.extend(backups[:16])
    result = []
    for value in candidates:
        if not isinstance(value, str) or not value or len(value) > 16384:
            continue
        try:
            url = value if value.startswith("https://") else base64.b64decode(
                value + "=" * (-len(value) % 4), validate=True).decode("utf-8")
            if any(ord(char) <= 32 or ord(char) == 127 for char in url):
                continue
            valid_media_url(url)
        except (ValueError, UnicodeError):
            continue
        if url not in result:
            result.append(url)
        if len(result) == 3:
            break
    return result


def compatible_codec_index(media):
    if media.moov:
        return media.moov
    # 未加密视频原本不需要解密索引；兼容回退仍读取实际 moov 校验编码。
    if type(media.total) is not int or not 8 <= media.total <= 512 * 1024 * 1024:
        raise ValueError("兼容视频长度无效")
    cursor = 0
    for unused in range(64):
        if cursor + 8 > media.total:
            break
        head = media.read_range(cursor, min(cursor + 15, media.total - 1))
        if len(head) < 8:
            break
        size, kind = struct.unpack_from(">I4s", head)
        header = 8
        if size == 1:
            if len(head) < 16:
                break
            size, header = struct.unpack_from(">Q", head, 8)[0], 16
        elif size == 0:
            size = media.total - cursor
        if size < header or cursor + size > media.total:
            break
        if kind == b"moov":
            if size > 8 * 1024 * 1024:
                break
            return media.read_range(cursor, cursor + size - 1)
        cursor += size
    raise ValueError("兼容视频索引无效")


def prepare_media(option, failed_urls=None):
    """开始播放前逐个初始化地址，不在播放途中混用文件或清晰度。"""
    failed_urls = set() if failed_urls is None else failed_urls
    candidates = [option]
    for url in option.get("backup_urls", [])[:2]:
        candidates.append(dict(option, url=url))
    rejected, other_failure, gateway = None, None, None
    for candidate in candidates:
        url = candidate.get("url")
        # 更新模型可能仍包含旧地址，同一次点播不重复探测已失败的地址。
        if url in failed_urls:
            continue
        try:
            # 每个候选重新读取索引；不沿用失败地址的长度、样本或解密偏移。
            media = RemoteMedia(candidate)
            if option.get("compatible_model"):
                expected = b"avcC" if option["codec"] in ("h264", "avc") else b"hvcC"
                codec_index = compatible_codec_index(media)
                if b"bv2C" in codec_index or expected not in codec_index:
                    raise ValueError("兼容视频索引未确认可用编码")
            return media
        except MediaAddressRejected as error:
            rejected = error
            failed_urls.add(url)
        except MediaGatewayError as error:
            gateway = error
            failed_urls.add(url)
        except (MediaReadError, requests.RequestException) as error:
            other_failure = error
            failed_urls.add(url)
    # 混合故障不能归因为地址失效；超时、网络和格式问题不扩大取源次数。
    if other_failure is not None:
        raise other_failure
    if gateway is not None:
        if rejected is not None:
            raise MediaReadError("视频地址出现不同类型的故障")
        raise gateway
    if rejected is not None:
        raise rejected
    raise MediaAddressRejected("更新后的模型没有未尝试的视频地址")


def prepare_stream(options, failed_urls):
    """只在同档地址全遇到临时网关故障时，用本集已有的较低档试一个地址。"""
    first = options[0]
    try:
        return prepare_media(first, failed_urls)
    except MediaGatewayError:
        for option in options[1:]:
            if (not first.get("codec") or option.get("codec") != first["codec"]
                    or not 0 < option.get("height", 0) < first.get("height", 0)
                    or option.get("url") in failed_urls):
                continue
            try:
                return prepare_media(dict(option, backup_urls=[]), failed_urls)
            except MediaAddressRejected as error:
                # 首选档发生的是网关故障，不把混合故障误判成所有地址过期。
                raise MediaReadError("备用清晰度暂不可用") from error
        raise


def valid_media_url(url):
    parsed = urlparse(url)
    host = parsed.hostname or ""
    allowed = ("qznovelvod.com", "fqnovelvod.com", "douyinvod.com")
    if parsed.scheme != "https" or parsed.username or parsed.password or parsed.port not in (None, 443) or not any(host == domain or host.endswith("." + domain) for domain in allowed):
        raise ValueError("视频地址不在允许的 CDN 范围内")
    return url


class RemoteMedia:
    def __init__(self, option):
        self.url = valid_media_url(option["url"])
        self.key = option["key"]
        self.total = None
        self.etag = None
        self.resume_lock = threading.Lock()
        self.resumed = False
        self.moov_offset, self.moov, self.samples, self.starts = 0, b"", [], []
        first_header = self.read_range(0, 15)
        if not self.key:
            return
        cursor, moov, media_ranges = 0, None, []
        for unused in range(64):
            if cursor == self.total:
                break
            head = first_header if cursor == 0 else self.read_range(cursor, min(cursor + 15, self.total - 1))
            if len(head) < 8:
                raise ValueError("视频文件头不完整")
            size, kind = struct.unpack_from(">I4s", head)
            header = 8
            if size == 1:
                if len(head) < 16:
                    raise ValueError("视频文件扩展头不完整")
                size, header = struct.unpack_from(">Q", head, 8)[0], 16
            elif size == 0:
                size = self.total - cursor
            if size < header or cursor + size > self.total:
                raise ValueError("视频文件结构越界")
            if kind == b"moov":
                if moov is not None or size > 8 * 1024 * 1024:
                    raise ValueError("视频元数据过大或重复")
                self.moov_offset = cursor
                moov = self.read_range(cursor, cursor + size - 1)
            elif kind == b"mdat":
                media_ranges.append((cursor + header, cursor + size))
            elif kind == b"moof":
                raise ValueError("暂不支持分片 MP4")
            cursor += size
        if cursor != self.total or moov is None:
            raise ValueError("未取得完整的视频索引")
        self.moov, self.samples = media_index(moov, self.total, media_ranges)
        self.starts = [sample[0] for sample in self.samples]

    def read_range(self, start, end):
        return b"".join(self._range_chunks(start, end))

    def _range_chunks(self, start, end, transport=None, resume=False):
        """一次 HTTP 区间请求内分块读取，避免等整段下载完才交给电视。"""
        if not 0 <= start <= end or end - start + 1 > 8 * 1024 * 1024:
            raise ValueError("视频读取区间无效")
        headers = {"Range": "bytes=%d-%d" % (start, end), "User-Agent": PLAY_UA, "Referer": "https://novel.snssdk.com/", "Origin": "https://novel.snssdk.com", "Accept-Encoding": "identity"}
        if resume and self.etag:
            headers["If-Range"] = self.etag
        # 单独读取文件头时自行关闭连接；播放时由本次播放器请求持有连接池。
        with (requests.Session() if transport is None else nullcontext(transport)) as session:
            session.trust_env = False
            if transport is not None and hasattr(session, "cookies"):
                session.cookies.clear()
            with session.get(self.url, headers=headers, timeout=(8, 20), allow_redirects=False, stream=True) as response:
                if response.status_code == 429 or response.headers.get("Retry-After"):
                    raise PlaybackBackoff("视频服务器要求等待")
                if response.status_code in (502, 503, 504):
                    raise MediaGatewayError("视频服务器暂时不可用")
                if response.status_code in (403, 404, 410):
                    # 这些状态不证明一定过期，但只值得重新获取当前集一次。
                    # 认证、限流、跳转和其他未知故障不触发这一恢复路径。
                    raise MediaAddressRejected("视频地址返回 HTTP %d" % response.status_code)
                match = re.fullmatch(r"bytes (\d+)-(\d+)/(\d+)", response.headers.get("Content-Range", ""))
                if response.status_code != 206 or not match:
                    raise MediaReadError("视频服务器不支持分段读取，或播放地址已过期")
                left, right, total = map(int, match.groups())
                if left != start or right != end or not end < total <= 512 * 1024 * 1024 or self.total not in (None, total):
                    raise ValueError("视频服务器返回的区间不一致")
                remaining = end - start + 1
                length = response.headers.get("Content-Length")
                if length is not None and int(length) != remaining:
                    raise ValueError("视频分段内容长度不一致")
                if response.headers.get("Content-Encoding", "identity").lower() != "identity":
                    raise ValueError("视频区间响应使用了不支持的压缩格式")
                tag = response.headers.get("ETag", "")
                if self.etag and tag and tag != self.etag:
                    raise ValueError("视频文件版本发生变化")
                if self.total is None and re.fullmatch(r'"[!-~]{1,200}"', tag):
                    self.etag = tag
                self.total = total
                # 网络层可以短读。按实际长度推进，并验证响应结束后再交出最后一块。
                last = None
                for content in response.iter_content(min(64 * 1024, remaining)):
                    if not content:
                        continue
                    remaining -= len(content)
                    if remaining < 0:
                        raise ValueError("视频分段内容长度不一致")
                    if remaining:
                        yield content
                    else:
                        last = content
                if last is None:
                    raise ShortMediaRead("视频分段内容长度不一致")
                yield last

    def content(self, start, end):
        return b"".join(self.iter_content(start, end))

    def iter_content(self, start, end):
        if not 0 <= start <= end < self.total:
            raise ValueError("视频读取区间无效")
        # 只在同一次本机 GET 内复用连接，不在不同播放器线程/剧集间共享。
        with requests.Session() as transport:
            while start <= end:
                stop = min(start + 1024 * 1024 - 1, end)
                resume = False
                while start <= stop:
                    try:
                        for data in self._range_chunks(start, stop, transport, resume):
                            yield self._content_part(data, start, start + len(data) - 1)
                            start += len(data)
                    except (requests.Timeout, requests.ConnectionError,
                            requests.exceptions.ChunkedEncodingError, ShortMediaRead) as error:
                        if isinstance(error, (requests.exceptions.SSLError, requests.exceptions.ProxyError)):
                            raise
                        with self.resume_lock:
                            if self.resumed:
                                raise
                            self.resumed = True
                        # 只补同一地址、同一文件、同一区间尚未交付的部分。
                        resume = True

    def _content_part(self, data, start, end):
        if self.key:
            data = bytearray(decrypt_part(data, start, self.samples, self.starts, self.key))
            left = max(start, self.moov_offset)
            right = min(end + 1, self.moov_offset + len(self.moov))
            if left < right:
                data[left - start:right - start] = self.moov[left - self.moov_offset:right - self.moov_offset]
        return bytes(data)


def parse_range(value, total):
    if not value:
        return 0, total - 1, 200
    match = re.fullmatch(r"bytes=(\d*)-(\d*)", value)
    if not match or not any(match.groups()):
        raise ValueError("请求区间无效")
    left, right = match.groups()
    if not left:
        if int(right) <= 0:
            raise ValueError("请求区间无效")
        start, end = max(0, total - int(right)), total - 1
    else:
        start = int(left)
        end = min(int(right), total - 1) if right else total - 1
    if not 0 <= start <= end < total:
        raise ValueError("请求区间超出文件")
    return start, end, 206


class MediaServer:
    def __init__(self):
        self.items, self.lock = {}, threading.Lock()
        self.slots = threading.BoundedSemaphore(4)
        owner = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def do_GET(self):
                self.serve(False)

            def do_HEAD(self):
                self.serve(True)

            def log_message(self, *args):
                pass

            def serve(self, head_only):
                # 每次媒体响应结束后关闭连接，提供明确的传输结束边界。
                # 这是片尾兼容措施；仍保留完整内容和 Range，不能替代宿主的切集事件。
                self.close_connection = True
                with owner.lock:
                    item = owner.items.get(self.path)
                if not item or item[1] < time.monotonic():
                    self.send_error(404)
                    return
                media = item[0]
                try:
                    start, end, status = parse_range(self.headers.get("Range"), media.total)
                except ValueError:
                    self.send_response(416)
                    self.send_header("Content-Range", "bytes */%d" % media.total)
                    self.send_header("Content-Length", "0")
                    self.send_header("Connection", "close")
                    self.end_headers()
                    return
                if not owner.slots.acquire(timeout=2):
                    self.send_error(503)
                    return
                try:
                    self.send_response(status)
                    self.send_header("Content-Type", "video/mp4")
                    self.send_header("Accept-Ranges", "bytes")
                    self.send_header("Content-Length", str(end - start + 1))
                    self.send_header("Cache-Control", "no-store")
                    self.send_header("Connection", "close")
                    if status == 206:
                        self.send_header("Content-Range", "bytes %d-%d/%d" % (start, end, media.total))
                    self.end_headers()
                    if not head_only:
                        for chunk in media.iter_content(start, end):
                            self.wfile.write(chunk)
                            if chunk and not item[3]:
                                with owner.lock:
                                    item[3] = True
                except (ValueError, RuntimeError, requests.RequestException) as error:
                    # 头已发出，不能把错误页写入视频。每次点播最多提示一次。
                    with owner.lock:
                        notify = owner.items.get(self.path) is item and not item[2]
                        if notify:
                            item[2] = True
                    if notify:
                        if isinstance(error, PlaybackBackoff):
                            show_notice("P08：视频服务要求等待，请稍后重试")
                        elif isinstance(error, MediaAddressRejected):
                            show_notice("P10：视频地址在传输时失效或被拒，请重新点播本集")
                        elif isinstance(error, requests.RequestException):
                            show_notice("P10：视频传输中断，请重新点播本集")
                        else:
                            show_notice("P10：视频分段读取失败，请重新点播本集")
                    self.close_connection = True
                except OSError:
                    # 播放器主动拖动、切集或返回时会关闭本机连接。
                    self.close_connection = True
                finally:
                    owner.slots.release()

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.server.daemon_threads = True
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def add(self, media):
        path = "/" + secrets.token_urlsafe(24) + ".mp4"
        with self.lock:
            self.items = {key: item for key, item in self.items.items() if item[1] > time.monotonic()}
            while len(self.items) >= 8:
                self.items.pop(next(iter(self.items)))
            # 媒体、失效时刻、传输报错、已向播放器交付过数据。
            self.items[path] = [media, time.monotonic() + 1800, False, False]
        return "http://127.0.0.1:%d%s" % (self.server.server_port, path)

    def readable(self, address):
        path = urlparse(address).path
        with self.lock:
            item = self.items.get(path)
            if not item or item[2] or not item[3] or item[1] <= time.monotonic():
                return False
        try:
            head = item[0].read_range(0, 15)
        except (MediaReadError, requests.RequestException, ValueError):
            return False
        with self.lock:
            return (len(head) == 16 and self.items.get(path) is item
                    and not item[2] and item[1] > time.monotonic())

    def close(self):
        self.server.shutdown()
        self.server.server_close()
        with self.lock:
            self.items.clear()


try:
    from base.spider import Spider as BaseSpider
except ModuleNotFoundError as error:
    # 本地验证不包含 Android 基类；电视上由影视仓提供该模块。
    if error.name not in ("base", "base.spider"):
        raise
    class BaseSpider:
        pass


class Spider(BaseSpider):
    def init(self, extend=""):
        if getattr(self, "client", None):
            self.destroy()
        lists = LocalLists()
        self.client = Client(lists)
        self.settings = PlaybackSettings(lists)
        self.last_play = None
        self.media_server = None
        self.play_lock = threading.Lock()
        self.details = {}
        self.deferred = {}
        self.recent_details = {}
        self.play_failures = {}
        self.detail_locks = [threading.Lock() for _ in range(8)]
        self.rank_pages = {}
        self.rank_lock = threading.Lock()
        self.catalog = SearchCatalog(lists)

    def getName(self):
        return "红果短剧"

    def getDependence(self):
        return []

    def homeContent(self, filter=False):
        return {"class": [{"type_id": key, "type_name": value} for key, value in RANKS.items()], "list": self.homeVideoContent()["list"]}

    def homeVideoContent(self):
        # 宿主选择“站点推荐”后读取此列表；插件不能覆盖宿主的豆瓣模式。
        return {"list": self.categoryContent("recommend", 1)["list"]}

    def categoryContent(self, tid, pg, filter=False, extend=None):
        if tid not in RANKS or not str(pg).isdigit() or not 1 <= int(pg) <= 1000:
            raise ValueError("分类或页码无效")
        page = int(pg)
        if tid in APP_RANKS:
            return self.app_rank(tid, page)
        route = WEB + "/rank/" + tid + ("?page=%d" % page if page > 1 else "")
        value = find_value(router_data(self.client.read(route, headers={"User-Agent": "Googlebot"})), "content")
        if not isinstance(value, dict) or not isinstance(value.get("rankList"), list):
            raise ValueError("榜单返回结构无效")
        pagination = value.get("pagination") or {}
        if int(pagination.get("pageNum", 1)) != page:
            raise ValueError("榜单未返回所请求的页面")
        items = cards(value["rankList"])
        self.catalog.remember(items)
        return {"list": items, "page": page, "pagecount": max(page, int(pagination.get("totalPages", page))), "limit": 20, "total": int(pagination.get("totalCount", len(items)))}

    def app_rank(self, tid, page):
        with self.rank_lock:
            now = time.monotonic()
            state = self.rank_pages.get(tid)
            if page == 1:
                state = {"time": now, "next": {1: None}, "pages": {}, "seen": set()}
            elif not state or now - state["time"] > 600 or page not in state["next"]:
                raise ValueError("请重新进入此榜单，从第一页开始浏览")
            if page in state["pages"]:
                return state["pages"][page]
            if page > 100:
                raise ValueError("已达到单次榜单浏览上限，请重新进入榜单")
            items, cursor, more = self.client.rank(APP_RANKS[tid], state["next"][page])
            items = [item for item in items if item["vod_id"] not in state["seen"]]
            more = more and bool(items)
            result = {"list": items, "page": page, "pagecount": page + int(more), "limit": 20}
            if not items:
                result["msg"] = "该榜单暂时没有可播放作品，请稍后重试"
                show_notice(result["msg"])
            # 网络失败时不提交新状态，重试仍请求同一页；各榜单游标独立。
            state["pages"][page] = result
            state["seen"].update(item["vod_id"] for item in items)
            if more:
                state["next"][page + 1] = cursor
            self.rank_pages[tid] = state
            self.catalog.remember(items)
            return result

    def searchContent(self, key, quick=False, pg=1):
        key = key.strip() if isinstance(key, str) else ""
        if not 1 <= len(key) <= 80 or any(ord(char) < 32 for char in key) or not str(pg).isdigit() or not 1 <= int(pg) <= 1000:
            raise ValueError("搜索词或页码无效")
        page = int(pg)
        query = {"query": key}
        if page == 1:
            with self.catalog.lock:
                self.catalog.pages.pop(key, None)
        else:
            query["page"] = page
        # 备用搜索的后续页使用同一份快照，在线查询的后续页也不能混入片单。
        paused = time.monotonic() < self.catalog.retry_at
        if page > 1 or paused:
            if page == 1:
                self.catalog.supplement(self.client, key, followup=True)
            local = self.catalog.page(key, page)
            if local is not None:
                return local
            if paused:
                show_notice("搜索暂不可用，请稍后重试或先浏览榜单")
                raise SearchUnavailable("搜索暂不可用")
        try:
            value = json.loads(self.client.read(WEB + SEARCH_PATH + "?" + urlencode(query)))
        except (RuntimeError, ValueError, requests.RequestException) as error:
            if isinstance(error, PlaybackBackoff):
                self.catalog.wait(error.seconds)
            elif isinstance(error, SearchUnavailable):
                self.catalog.retry_at = max(self.catalog.retry_at, time.monotonic() + 30)
            if page == 1:
                if isinstance(error, SearchUnavailable):
                    self.catalog.supplement(self.client, key)
                local = self.catalog.page(key, page)
                if local is not None:
                    return local
            show_notice("搜索服务暂时不可用，请稍后重试")
            raise
        if not isinstance(value, dict) or not isinstance(value.get("searchList"), list) or value.get("pageNum") != page:
            raise ValueError("搜索返回结构或页码无效")
        matching = matching_search_rows(value["searchList"], key)
        items = cards(matching)
        self.catalog.remember(items)
        result = {"list": items, "page": page, "pagecount": max(page, int(value.get("totalPages", page))), "limit": 10, "total": int(value.get("totalCount", len(items)))}
        if len(matching) != len(value["searchList"]):
            # 上游总数包含无关推荐，不能拿它当成过滤后的匹配总数。
            result.pop("total")
        if not items:
            if page == 1:
                self.catalog.supplement(self.client, key, online_empty=True)
                local = self.catalog.page(key, page, online_empty=True)
                if local is not None:
                    return local
            if not value["searchList"]:
                result["pagecount"] = page
                result["total"] = 0
            result["msg"] = "本页未找到匹配作品，请换个剧名或关键词" if result["pagecount"] > page else "未找到匹配作品，请换个剧名或关键词"
            show_notice(result["msg"])
        return result

    def detailContent(self, ids):
        if not isinstance(ids, list) or len(ids) != 1:
            raise ValueError("请选择一部短剧")
        identifier = require_id(ids[0])
        self.settings.check()
        with self.detail_locks[int(identifier) % len(self.detail_locks)]:
            recent = self.recent_details.get(identifier)
            if recent and identifier in self.details and 0 <= time.monotonic() - recent[0] < 60:
                return self._display_detail(dict(recent[1]))
            try:
                return self._fetch_detail(identifier)
            except (RuntimeError, ValueError, requests.RequestException) as error:
                self._forget_detail(identifier)
                show_notice(detail_notice(error))
                raise

    def _fetch_detail(self, identifier):
        try:
            raw = self.client.read(WEB + "/detail?series_id=" + identifier)
        except DETAIL_TRANSIENT:
            # 从已浏览的海报进入时，网页超时仍可使用同一作品的官方目录。
            item = self.catalog.lookup(identifier)
            if not item:
                raise
            try:
                videos = self.client.official_episode_ids(identifier)
            except CATALOG_TRANSIENT as error:
                # 海报上必须明确写着总集数，不能把热度、评分或计划更新数当成集数。
                label = re.fullmatch(r"(?:共|全)\s*([1-9][0-9]{0,3})\s*集", item.get("vod_remarks", ""))
                if not label or not episode_count(int(label[1])):
                    raise
                return self._defer_detail(item, int(label[1]), error)
            return self._complete_detail(item, videos)
        tree = router_data(raw)
        value = find_value(tree, "seriesDetail")
        if not isinstance(value, dict):
            raise ValueError("网页缺少剧集详情")
        item = card(value)
        if item["vod_id"] != identifier:
            raise ValueError("返回的剧集与请求不一致")
        if value.get("disable_play") or value.get("reservationOnly"):
            raise ValueError("作品当前不可播放")
        previous = self.catalog.lookup(identifier) or {}
        try:
            self.catalog.remember_related(tree, raw)
        except (TypeError, ValueError, AttributeError, RecursionError, OSError):
            # 关联作品仅用于补充搜索，不能让可选集的正片消失。
            pass
        count = published_count(value)
        videos = value.get("vid_list")
        if not isinstance(videos, list) or len(videos) > 2000 or (not videos and not count):
            raise ValueError("剧集列表为空或超出限制")
        try:
            videos = [require_id(video) for video in videos]
        except ValueError:
            videos = []
        edition = self.client.check_edition(identifier, value, previous.get("vod_name"))
        if not videos or len(set(videos)) != len(videos) or (count and len(videos) != count):
            # 仅官网明确标注“全 N 集”的已完结作品可在故障时复用更早的核验记录。
            complete = count and re.fullmatch(r"全\s*%d\s*集" % count, str(value.get("episode_right_text", "")))
            lifetime = FINISHED_RETENTION if edition else EPISODE_RETENTION if complete else 1800
            try:
                videos = self.client.official_episode_ids(identifier, count, lifetime, edition)
            except CATALOG_TRANSIENT as error:
                videos = self.client.recent_ids(identifier, count, lifetime, edition)
                if not videos:
                    if not count:
                        raise
                    return self._defer_detail(item, count, error, lifetime, edition)
        return self._complete_detail(item, videos, edition)

    def _forget_detail(self, identifier):
        if self.last_play and self.last_play[0] == identifier:
            self.last_play = None
        self.details.pop(identifier, None)
        self.recent_details.pop(identifier, None)
        self.play_failures.pop(identifier, None)
        self.deferred.pop(identifier, None)

    def _defer_detail(self, item, count, error, lifetime=1800, edition=None):
        identifier = item["vod_id"]
        self._forget_detail(identifier)
        self.deferred[identifier] = (time.monotonic(), count, dict(item), lifetime, edition)
        while len(self.deferred) > 32:
            self.deferred.pop(next(iter(self.deferred)))
        self.catalog.remember([item])
        return position_list(item, count, error)

    def _complete_detail(self, item, videos, edition=None):
        identifier = item["vod_id"]
        self.deferred.pop(identifier, None)
        item["vod_play_from"] = "红果短剧"
        item["vod_play_url"] = "#".join("第%d集$%s:%s" % (index + 1, identifier, video) for index, video in enumerate(videos))
        item["vod_remarks"] = "共 %d 集" % len(videos)
        self.details[identifier] = tuple(videos)
        if self.client.recent_ids(identifier, len(videos), 300, edition) == videos:
            self.recent_details[identifier] = (time.monotonic(), dict(item))
        else:
            self.recent_details.pop(identifier, None)
        self.catalog.remember([item])
        while len(self.details) > 32:
            self._forget_detail(next(iter(self.details)))
        return self._display_detail(item)

    def _display_detail(self, item):
        # 部分影视仓版本不显示短提示。仅在本剧重新打开时展示，避免污染搜索片单。
        identifier = item["vod_id"]
        failure = self.play_failures.get(identifier)
        videos = self.details.get(identifier, ())
        if failure and 0 <= time.monotonic() - failure[0] < 600 and failure[1] in videos:
            prefix = "【%s】第%d集：%s。集号 %d/%d，设置 R%d\n"
            item["vod_content"] = (prefix % (failure[2], videos.index(failure[1]) + 1, failure[3],
                                             len(videos), len(videos), failure[4])
                                   + item.get("vod_content", ""))
        elif failure:
            self.play_failures.pop(identifier, None)
        return {"list": [item]}

    def _resolve_position(self, series_id, number, count):
        """仅用同一作品的有序目录解析集序。历史记录重开时重新核对作品。"""
        if not 1 <= number <= count <= 2000:
            raise ValueError("集序超出范围")
        with self.detail_locks[int(series_id) % len(self.detail_locks)]:
            videos = self.details.get(series_id)
            if videos is None:
                pending = self.deferred.get(series_id)
                if pending and 0 <= time.monotonic() - pending[0] < 300:
                    if pending[1] != count:
                        raise ValueError("选集目录已更新")
                    videos = self.client.official_episode_ids(series_id, count, pending[3], pending[4])
                    self._complete_detail(dict(pending[2]), videos, pending[4])
                else:
                    self._fetch_detail(series_id)
                    videos = self.details.get(series_id)
                    if not videos:
                        raise TemporaryDetailError("暂未取得数字集号")
            if len(videos) != count:
                raise ValueError("选集目录已更新")
            return videos[number - 1]

    def _options(self, video_id, settings):
        rows = self.client.options(video_id)
        height = settings["preferredHeight"]
        if height == 720 or len(rows) < 2:
            return rows
        return sorted(rows, key=lambda row: (row.get("codec") in ("bytevc1", "hevc", "h265"),
                                             abs((row.get("height") or 0) - height)))

    @staticmethod
    def _player_result(url):
        return {"parse": 0, "playUrl": "", "url": url, "header": {}, "format": "video/mp4"}

    def playerContent(self, flag, id, vipFlags=None):
        parts = str(id).split(":")
        if len(parts) != 2:
            raise ValueError("播放参数无效")
        series_id = require_id(parts[0])
        position = re.fullmatch(r"ep([1-9][0-9]{0,3})of([1-9][0-9]{0,3})", parts[1])
        video_id = None if position else require_id(parts[1])
        with self.play_lock:
            stage = "剧集校验"
            self.play_failures.pop(series_id, None)
            try:
                if position:
                    video_id = self._resolve_position(series_id, int(position[1]), int(position[2]))
                elif series_id not in self.details:
                    self.detailContent([series_id])
                    if series_id in self.deferred:
                        raise TemporaryDetailError("暂未取得数字集号")
                if video_id not in self.details.get(series_id, ()):
                    raise ValueError("该集不在当前剧集列表中")
                self.settings.check()
                settings = self.settings.current
                stage = "播放接口"
                previous = self.last_play
                # 同剧切集时，等新一集准备好再替换上一集。换剧、过期或关闭重播立即清除。
                if previous and (previous[0] != series_id
                                 or not 0 <= time.monotonic() - previous[2] < settings["replaySeconds"]):
                    previous = self.last_play = None
                if previous and previous[1] == video_id:
                    # 本集重开失败时，只有通过下方可读性检查才能继续复用。
                    self.last_play = None
                try:
                    options = self._options(video_id, settings)
                except EmptyResponse as error:
                    # 只复用当前实例实际交付过的同一集；不续期，不保存视频链接到磁盘。
                    if (error.origin in ("", "routes") and previous and previous[:2] == (series_id, video_id)
                            and 0 <= time.monotonic() - previous[2] < settings["replaySeconds"]
                            and self.media_server and self.media_server.readable(previous[3])):
                        self.last_play = previous
                        return self._player_result(previous[3])
                    raise
                stage = "视频读取"
                failed_urls = set()
                try:
                    media = prepare_stream(options, failed_urls)
                except MediaAddressRejected:
                    # 正常起播没有额外请求。全部地址均被拒后只重新获取一次，
                    # 沿用当前身份和目标集，并重新构建媒体索引再交给播放器。
                    stage = "更新播放信息"
                    options = self._options(video_id, settings)
                    stage = "视频读取"
                    media = prepare_stream(options, failed_urls)
                stage = "本机播放服务"
                if self.media_server is None:
                    self.media_server = MediaServer()
                url = self.media_server.add(media)
                self.last_play = (series_id, video_id, time.monotonic(), url)
                return self._player_result(url)
            except TemporaryDetailError as error:
                if position or series_id in self.deferred:
                    show_notice(detail_notice(error))
                raise
            except Exception as error:
                # 宿主把异常统一显示为“获取播放信息错误”；只显示固定的
                # 阶段描述，第三方异常可能包含带签名地址，不能直接弹出。
                if stage == "剧集校验" and isinstance(error, DETAIL_TRANSIENT):
                    # 直接打开数字集号时 detailContent 已给出提示。
                    if position:
                        show_notice(detail_notice(error))
                    raise
                if isinstance(error, PlaybackBackoff):
                    message = "P08：播放服务要求等待，请稍后重试"
                elif isinstance(error, MediaAddressRejected):
                    message = "P09：视频地址被拒绝或失效，更新一次后仍不可用"
                elif isinstance(error, EmptyResponse):
                    reason = {"setup": "播放初始化返回空内容", "routes": "获取播放地址3次均为空",
                              "format": "兼容格式接口返回空内容"}.get(error.origin, stage + "返回空内容")
                    message = "P01：%s，请稍后重试" % reason
                elif isinstance(error, requests.Timeout):
                    message = "P02：%s超时，请检查电视网络" % stage
                elif isinstance(error, requests.RequestException):
                    message = "P03：%s连接失败，请检查电视网络" % stage
                else:
                    message = {
                        "播放接口": "P04：未取得有效播放信息，请稍后重试",
                        "更新播放信息": "P04：更新播放信息失败，请稍后重试",
                        "视频读取": "P05：视频地址读取或格式处理失败",
                        "本机播放服务": "P06：电视本机播放服务启动或响应失败",
                        "剧集校验": "P07：剧集信息校验失败，请重新进入详情",
                    }[stage]
                if stage != "剧集校验":
                    code, reason = message.split("：", 1)
                    self.play_failures[series_id] = (time.monotonic(), video_id, code, reason.split("，")[0],
                                                     settings["revision"])
                show_notice(message)
                raise

    def localProxy(self, param):
        return [404, "text/plain; charset=utf-8", "无此接口"]

    def isVideoFormat(self, url):
        return str(url).startswith("http://127.0.0.1:") and str(url).endswith(".mp4")

    def manualVideoCheck(self):
        return False

    def liveContent(self, url):
        return ""

    def action(self, action):
        return ""

    def destroy(self):
        if getattr(self, "settings", None):
            self.settings.close()
        self.last_play = None
        if self.media_server:
            self.media_server.close()
            self.media_server = None
        if getattr(self, "client", None):
            self.client.session.close()
