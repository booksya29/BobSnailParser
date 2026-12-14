from .ashan_parser_product import AshanParser
from .schemas.row_in_table import OneRow
from .MainParser import ProductParser
from .atb_async_parser_product import AtbParser
from .fora_parser_product import ForaParser
from .fozzy_parser_product import FozzyParser
from .metro_parser_product import MetroParser
from .novus_parser_product import NovusParser
from .silpo_parser_product import SilpoParser
from .tavria_parser_product import TavriaParser
from .varus_parser_product import VarusParser


from .new_tab.Ashan.ashan_banderu import AshanBenderuParser
from .new_tab.Ashan.ashan_dnipro import AshanDniproParser
from .new_tab.Ashan.ashan_lviv import AshanLvivParser
from .new_tab.Ashan.ashan_odesa import AshanOdesaParser

from .new_tab.atb.atb_dnipro import AtbDniproZoryanaParser
from .new_tab.atb.atb_kyiv import AtbKyivParser

from.new_tab.silpo.silpo_dnipro import SilpoDniproParser
from.new_tab.silpo.silpo_kyiv import SilpoKyivParser
from.new_tab.silpo.silpo_lviv import SilpoLvivParser


from .new_tab.Metro.dripro_metro import MetroDniproParser
from .new_tab.Metro.kharkiv_metro import MetroKharkivParser
from .new_tab.Metro.kyiv_metro import MetroKyivParser
from .new_tab.Metro.lviv_metro import MetroLvivParser
from .new_tab.Metro.odesa_metro import MetroOdesaParser


from .new_tab.fozzy.dnipro_fozzy import FozzyDniproParser
from .new_tab.fozzy.kyiv_fozzy_zabolotnogo import FozzyKyivParser

from .new_tab.varus.dnipro_varus_panikahi import VarusDniproParser
from .new_tab.varus.kyiv_varus_malushka import VarusKyivParser

from .new_tab.fora.kyiv_fora_berest import ForaKyivParser

from .new_tab.novus.kyiv_novus_zdolbunivska import NovusKyivParser