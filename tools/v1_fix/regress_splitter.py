# -*- coding: utf-8 -*-
"""regress_splitter.py -- splitter regression harness.

MUST: 83 glued strings the splitter has to break up.
KEEP: 87 literals / already-correct strings it must leave alone.
Both lists are the accumulated evidence of every repair round;
a patch is only accepted at 0 misses / 0 regressions.

Needs $V1DIR/work.docx (default /tmp/v1) -- the clean pre-stage-1
deliverable, used only to build the per-document dictionary."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
V1 = os.environ.get('V1DIR', '/tmp/v1')
sys.path.insert(0, HERE)
os.chdir(REPO)
import zipfile; import splitter
from lxml import etree
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
zs=zipfile.ZipFile(REPO+'/RTL_olycom-软件web配置说明-v1.0.docx'); sd=etree.fromstring(zs.read('word/document.xml'))
SRC=[''.join((t.text or '') for t in p.iter(W+'t')) for p in sd.iter(W+'p')]
z=zipfile.ZipFile(V1+'/work.docx'); dd=etree.fromstring(z.read('word/document.xml'))
OUT=[''.join((t.text or '') for t in p.iter(W+'t')) for p in dd.iter(W+'p')]
S=splitter.Splitter(src_texts=SRC, doc_texts=OUT)
MUST=["portformatandclickthegobutton","regardlessofphysicallocation","ConfigureVirtualRouterRedundancyProtocol","ConfiguretheRouterIP","VLANOverview","Configure Routing Parameters for theSwitch175","ConfiguretheMulticastAdminBoundary","ConfigureBasicVLANSettings","ConfigureAdvancedSTPSettings","VieworDeleteMACACLBindingsintheMACBindingTable","DynamicARPInspection","PortDetailedStatistics","AcceptableFrameTypes","InternalVLANAllocationBase","BridgeIdentifier","AggregationGroupManagement","AddressBindingManagement","RSPANSourceDestinationSwitchConfiguration","DualFirmwareManagement","Table17.SDMTemplatePreferenceSummary","AppendixCAcronyms and Abbreviations","ConfiguretheIP Interfaceonpage336","thedestinationMACaddressofthepacketisamulticastaddress","Thisdocumentdescribestheproceduresforconfiguringandmonitoringtheswitchusingthewebmanagementinterface","excludingASexternalLSAs","TemporaryLogInformation","theSwitchRetainsAllChanges","MulticastBSRCandidateConfiguration","ACLBindingPortConfiguration","ConfigureaLoginAuthenticationList","ConfigureaPortSecurityInterface","MulticastPIMNeighbor","802.1XAuthenticationRoles","youmustreenableOSPFforthechangetotakeeffect","localIPv6nexthopaddress","areasspecifiedinRFC1213","dot1xauthentication","SNMPv3users","SHA256hash","EUI64address","GS3100series","IEEE802.1Xstandard","In the Advertise list,selectEnableorDisabl.","The802.1ptoQueueMappingscreenalsodisplaystheCurrent802.1pPriorityMappingtable.","IntheOSPFv3Intrafield,specifytheOSPFv3intraroutepreferencevalueintherouter.Therange is1to255.The defaultvalue is110.","When the number of nondefaultexternal LSAs exceeds a configured limit,the router enters an overflow state.","Thedefaultvalueis3.","Thevaluerangeofvaluesis1to16777214.","datagrams discarded because datagram frame didn'tcarryenoughdata.","Setsthepolicingactiontomarkdscpef.","Med.Setsthepolicymarktoipdscpaf31.","IntheAdvNSIntervalfield,specify the interval.","the802.1pheadertoaspecifiedDSCPvalue","the802.1puserprioritybitsaremapped","ReceivedDatagramsDiscardedDutToTruncatedData","thelocalrouterignoresanyIGMPv1andIGMPv3leavemessages","tobeadvertisedinMLDv2queriesonthisinterface","thatentrywiththematchinghroupIPisdisplayed","powerdeliveryofupto60Wperport.","IntheAdvReachableIntervalfield,specify the router advertisement time.","Map802.1pPrioritiestoQueues","TracerouteIPv4","NoIEEEstandardexistsyetforUPoE.OLYCOMUPoEsupportspowerdeliveryofupto60Wperport.","isnottheAllDrRoutersorAllSpfRoutersmulticastaddresses","IntheICMPv6Rate Limit Error Interval field,specify the value","IntheDHCPv6Client Mode list,select to Enable or Disable","802.1ptoQueueMapping","AnareaIDisa32-bitintegerindotted-decimalformatthatuniquelyidentifiestheareatowhicharouter interfaceconnects.","UsetheVLANIDfield","ClicktheGobutton","IntheAreaIDfield,specifytheareaID","ThedefaultisNone","nondefaultexternal","ViewIPStatistics","Table67.IPStatistics","RootPathCost","AutoCalculatedExternalPortPathCost","TxandRx.监视","SrcIPandSrcTCP/UDPPort.报文","PortUpTimeSinceCountersLastCleared","ConfiguretheMulticastAdminBoundary","GS3000/GS3100/GS3600allowACLstobeboundtophysicalportsandLAGs.","ThisexampleshowshowtocreateanMSTPinstancefromtheGS3000/GS3100/GS3600switch.",]
KEEP=["ipForwDatagrams","ifIndex","sFlow","sFlowAgent","sFlowRcvrTable","etherStatsPkts","IpInReceives","IcmpInErrors","IpRoutingDiscards","IpInUnknownProtos","IcmpInSrcQuenchs","IcmpOutAddrMasks","IcmpInTimestamps","00:03:6 B-CISCO1","IEEE 802.11W ire less LANs","UpTime","x.x.x.x format","NOSRTM_0.0.26.112-B5_20261106","FASTPATH-POWER-ETHERNETMIB","CONSIDER","PROVIDER","ALLOW","EXECUTE","VALID","WIDER","OVERRIDE","IDS","SIEMENS","MSTP528","ACL432","administratively","reauthentication","acknowledgements","reinitialization","organizationally","unsynchronized","nonconfigurable","logout","login","username","applet","failover","rollback","workflow","realtime","runtime","uplink","downlink","metadata","webpage","synchronized","configurable","reconfigurable","preconfigured","interdomain","Ipv4","IPv4 Data Center","DHCP REQUEST","Java®applet","Multiple Registration Protocol Overview","Energy Efficient Ethernet (from the IEEE 802.3az Energy Efficient Ethernet Task Force)","Power over Ethernet. Corresponds to the IEEE 802.3AF standard which supports power delivery of up to 15.4W per port.","Ip Routing Discards","LSA Ack interval","This parameter shows group compatibility mode (v1, v2, and v3) for this group on the specified interface.","This field displays the default metric if one was already set, or blank if one was not configured earlier. The valid values are 1 to 16777214.","00:01:E3-SIEMENS","00:1B:4F-AVAYA2","00:04:13 - SNOM","NOSRTM","dot1dStpPortPathCost","http://support.netgear.com/","2026-1109-01","November 2026","GS3100","GS3600","GS3000","MSTP_api.c","don't care","class E addresses","802.1p value","DOT1S","n seconds","an X appears","0.0.26.112","v1.0","10G 8-SFP Series Managed Switch"]
miss=[]; reg=[]
for t in MUST:
    r=S.repair(t)
    if r==t: miss.append(t)
for t in KEEP:
    r=S.repair(t)
    if r!=t: reg.append((t,r))
print('MUST-split misses: %d/%d' % (len(miss), len(MUST)))
for t in miss: print('   MISS %r' % t[:100])
print('KEEP regressions: %d/%d' % (len(reg), len(KEEP)))
for t,r in reg: print('   REG  in=%r\n        out=%r' % (t[:100], r[:100]))
print('\n--- spot results ---')
for t in ["In the Advertise list,selectEnableorDisabl.","The802.1ptoQueueMappingscreenalsodisplaystheCurrent802.1pPriorityMappingtable.","IntheOSPFv3Intrafield,specifytheOSPFv3intraroutepreferencevalueintherouter.Therange is1to255.The defaultvalue is110.","When the number of nondefaultexternal LSAs exceeds a configured limit,the router enters an overflow state.","Thedefaultvalueis3.","Thevaluerangeofvaluesis1to16777214.","datagrams discarded because datagram frame didn'tcarryenoughdata.","Setsthepolicingactiontomarkdscpef.","Med.Setsthepolicymarktoipdscpaf31.","IntheAdvNSIntervalfield,specify the interval.","the802.1pheadertoaspecifiedDSCPvalue","ReceivedDatagramsDiscardedDutToTruncatedData","thelocalrouterignoresanyIGMPv1andIGMPv3leavemessages","tobeadvertisedinMLDv2queriesonthisinterface","thatentrywiththematchinghroupIPisdisplayed","powerdeliveryofupto60Wperport.","Map802.1pPrioritiestoQueues","TracerouteIPv4","isnottheAllDrRoutersorAllSpfRoutersmulticastaddresses","AnareaIDisa32-bitintegerindotted-decimalformatthatuniquelyidentifiestheareatowhicharouter interfaceconnects.","youmustreenableOSPFforthechangetotakeeffect","localIPv6nexthopaddress","Table17.SDMTemplatePreferenceSummary","ConfiguretheIP Interfaceonpage336"]:
    print('IN : %s\nOUT: %s' % (t[:105], S.repair(t)[:105]))
