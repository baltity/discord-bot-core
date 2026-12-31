require("dotenv").config();
const {
  Client, GatewayIntentBits, Partials, REST, Routes, SlashCommandBuilder,
  EmbedBuilder, PermissionFlagsBits, ChannelType, ActionRowBuilder, ButtonBuilder,
  ButtonStyle, ModalBuilder, TextInputBuilder, TextInputStyle, AttachmentBuilder
} = require("discord.js");
const Database = require("better-sqlite3");
const path = require("node:path");

const token = (process.env.DISCORD_TOKEN || "").trim();
if (!token) { console.error("[BeachPvP] DISCORD_TOKEN is missing. Add a new token in LumikoMC."); process.exit(1); }
const id = k => { const n = Number(process.env[k] || 0); return Number.isSafeInteger(n) && n > 0 ? n : 0; };
const cfg = {
  guild:id("GUILD_ID"), staff:id("STAFF_ROLE_ID"), category:id("TICKET_CATEGORY_ID"),
  applications:id("APPLICATIONS_CHANNEL_ID"), partnerships:id("PARTNERSHIPS_CHANNEL_ID"),
  suggestions:id("SUGGESTIONS_CHANNEL_ID"), logs:id("LOG_CHANNEL_ID"), welcome:id("WELCOME_CHANNEL_ID"),
  server:process.env.SERVER_NAME || "BeachPvP",
  primary:parseInt((process.env.EMBED_COLOR_PRIMARY || "FDD43D").replace("#",""),16),
  secondary:parseInt((process.env.EMBED_COLOR_SECONDARY || "1EC0EB").replace("#",""),16)
};
const db = new Database(process.env.DATABASE_PATH || path.join(__dirname,"beachpvp.sqlite"));
db.pragma("journal_mode = WAL");
db.exec("CREATE TABLE IF NOT EXISTS tickets(channel_id TEXT PRIMARY KEY,guild_id TEXT,owner_id TEXT,kind TEXT); CREATE TABLE IF NOT EXISTS warnings(id INTEGER PRIMARY KEY AUTOINCREMENT,guild_id TEXT,user_id TEXT,moderator_id TEXT,reason TEXT,created_at TEXT DEFAULT CURRENT_TIMESTAMP); CREATE TABLE IF NOT EXISTS suggestions(message_id TEXT PRIMARY KEY,guild_id TEXT,author_id TEXT,status TEXT DEFAULT 'pending');");
const client = new Client({intents:[GatewayIntentBits.Guilds,GatewayIntentBits.GuildMembers,GatewayIntentBits.GuildMessages,GatewayIntentBits.MessageContent],partials:[Partials.Message,Partials.Channel]});
const em = (title,description="",cyan=false) => new EmbedBuilder().setColor(cyan?cfg.secondary:cfg.primary).setTitle(String(title).slice(0,256)).setDescription(String(description).slice(0,4000)).setTimestamp().setFooter({text:cfg.server});
const staff = m => m && (m.permissions.has(PermissionFlagsBits.ManageGuild)||m.permissions.has(PermissionFlagsBits.Administrator)||(cfg.staff&&m.roles.cache.has(String(cfg.staff))));
async function log(guild, payload) { if(!guild||!cfg.logs)return; const c=await guild.channels.fetch(String(cfg.logs)).catch(()=>null); if(c&&c.isTextBased())await c.send(payload).catch(e=>console.error("Log error:",e.message)); }
async function answer(i,p) { return i.replied||i.deferred?i.followUp(p):i.reply(p); }
const row = x => new ActionRowBuilder().addComponents(x);
const input = (id,label,style=TextInputStyle.Short,max=900) => new TextInputBuilder().setCustomId(id).setLabel(label).setStyle(style).setMaxLength(max).setRequired(true);
async function openTicket(i,kind="ticket") {
  const g=i.guild;if(!g)return answer(i,{content:"Use this in the BeachPvP server.",ephemeral:true});
  const old=db.prepare("SELECT channel_id FROM tickets WHERE guild_id=? AND owner_id=? AND kind=?").get(g.id,i.user.id,kind);
  if(old){const c=await g.channels.fetch(old.channel_id).catch(()=>null);if(c)return answer(i,{content:"You already have an open ticket: "+c,ephemeral:true});db.prepare("DELETE FROM tickets WHERE channel_id=?").run(old.channel_id);}
  const category=cfg.category?await g.channels.fetch(String(cfg.category)).catch(()=>null):null;
  const overwrites=[
    {id:g.roles.everyone.id,deny:[PermissionFlagsBits.ViewChannel]},
    {id:i.user.id,allow:[PermissionFlagsBits.ViewChannel,PermissionFlagsBits.SendMessages,PermissionFlagsBits.ReadMessageHistory,PermissionFlagsBits.AttachFiles]},
    {id:client.user.id,allow:[PermissionFlagsBits.ViewChannel,PermissionFlagsBits.SendMessages,PermissionFlagsBits.ManageChannels,PermissionFlagsBits.ReadMessageHistory]}
  ];
  if(cfg.staff)overwrites.push({id:String(cfg.staff),allow:[PermissionFlagsBits.ViewChannel,PermissionFlagsBits.SendMessages,PermissionFlagsBits.ReadMessageHistory]});
  const safe=i.user.username.toLowerCase().replace(/[^a-z0-9-]/g,"").slice(0,30)||i.user.id;
  const ch=await g.channels.create({name:kind+"-"+safe,type:ChannelType.GuildText,parent:category&&category.type===ChannelType.GuildCategory?category.id:undefined,permissionOverwrites:overwrites,topic:"owner_id="+i.user.id});
  db.prepare("INSERT OR REPLACE INTO tickets VALUES(?,?,?,?)").run(ch.id,g.id,i.user.id,kind);
  await ch.send({content:i.user.toString(),embeds:[em("BeachPvP • "+kind,"Describe what you need help with.")],components:[row(new ButtonBuilder().setCustomId("ticket:close").setLabel("Close ticket").setEmoji("🔒").setStyle(ButtonStyle.Danger))]});
  return answer(i,{content:"Your private channel is ready: "+ch,ephemeral:true});
}
async function closeTicket(i) {
  const ch=i.channel,rec=db.prepare("SELECT owner_id FROM tickets WHERE channel_id=?").get(ch.id);
  if(!rec)return answer(i,{content:"This is not a registered ticket.",ephemeral:true});
  if(i.user.id!==rec.owner_id&&!staff(i.member))return answer(i,{content:"Only the ticket creator or staff can close it.",ephemeral:true});
  await i.deferReply({ephemeral:true});
  const msgs=await ch.messages.fetch({limit:100}).catch(()=>null);
  const transcript=msgs?[...msgs.values()].sort((a,b)=>a.createdTimestamp-b.createdTimestamp).map(m=>"["+new Date(m.createdTimestamp).toISOString()+"] "+m.author.tag+": "+m.content+" "+m.attachments.map(a=>a.url).join(" ")).join("\n"):"Transcript unavailable.";
  await log(i.guild,{embeds:[em("Ticket closed","Channel: **"+ch.name+"**\nClosed by: "+i.user)],files:[new AttachmentBuilder(Buffer.from(transcript),{name:ch.name+"-transcript.txt"})]});
  db.prepare("DELETE FROM tickets WHERE channel_id=?").run(ch.id);
  await i.editReply("Ticket closed.");await ch.delete("Ticket closed by "+i.user.tag).catch(console.error);
}
const commands=[
 new SlashCommandBuilder().setName("setup").setDescription("Post the BeachPvP community panel.").setDefaultMemberPermissions(PermissionFlagsBits.ManageGuild),
 new SlashCommandBuilder().setName("close").setDescription("Close this support ticket."),
 new SlashCommandBuilder().setName("warn").setDescription("Warn a member.").setDefaultMemberPermissions(PermissionFlagsBits.ModerateMembers).addUserOption(o=>o.setName("member").setDescription("Member").setRequired(true)).addStringOption(o=>o.setName("reason").setDescription("Reason").setRequired(true)),
 new SlashCommandBuilder().setName("warnings").setDescription("View saved warnings.").setDefaultMemberPermissions(PermissionFlagsBits.ModerateMembers).addUserOption(o=>o.setName("member").setDescription("Member").setRequired(true)),
 new SlashCommandBuilder().setName("timeout").setDescription("Timeout a member.").setDefaultMemberPermissions(PermissionFlagsBits.ModerateMembers).addUserOption(o=>o.setName("member").setDescription("Member").setRequired(true)).addIntegerOption(o=>o.setName("minutes").setDescription("Minutes").setMinValue(1).setMaxValue(40320).setRequired(true)).addStringOption(o=>o.setName("reason").setDescription("Reason").setRequired(true)),
 new SlashCommandBuilder().setName("kick").setDescription("Kick a member.").setDefaultMemberPermissions(PermissionFlagsBits.KickMembers).addUserOption(o=>o.setName("member").setDescription("Member").setRequired(true)).addStringOption(o=>o.setName("reason").setDescription("Reason").setRequired(true)),
 new SlashCommandBuilder().setName("ban").setDescription("Ban a member.").setDefaultMemberPermissions(PermissionFlagsBits.BanMembers).addUserOption(o=>o.setName("member").setDescription("Member").setRequired(true)).addStringOption(o=>o.setName("reason").setDescription("Reason").setRequired(true)),
 new SlashCommandBuilder().setName("purge").setDescription("Delete up to 100 messages.").setDefaultMemberPermissions(PermissionFlagsBits.ManageMessages).addIntegerOption(o=>o.setName("amount").setDescription("Amount").setMinValue(1).setMaxValue(100).setRequired(true)),
 new SlashCommandBuilder().setName("announce").setDescription("Send an announcement.").setDefaultMemberPermissions(PermissionFlagsBits.ManageGuild).addStringOption(o=>o.setName("title").setDescription("Title").setRequired(true)).addStringOption(o=>o.setName("message").setDescription("Message").setRequired(true)).addChannelOption(o=>o.setName("channel").setDescription("Channel")),
 new SlashCommandBuilder().setName("embed").setDescription("Create a branded embed.").setDefaultMemberPermissions(PermissionFlagsBits.ManageMessages).addStringOption(o=>o.setName("title").setDescription("Title").setRequired(true)).addStringOption(o=>o.setName("description").setDescription("Description").setRequired(true)).addBooleanOption(o=>o.setName("cyan").setDescription("Use cyan")),
 new SlashCommandBuilder().setName("suggest").setDescription("Submit a suggestion."),
 new SlashCommandBuilder().setName("poll").setDescription("Create a yes/no poll.").setDefaultMemberPermissions(PermissionFlagsBits.ManageMessages).addStringOption(o=>o.setName("question").setDescription("Question").setRequired(true)),
 new SlashCommandBuilder().setName("serverinfo").setDescription("Show server information."),
 new SlashCommandBuilder().setName("userinfo").setDescription("Show member information.").addUserOption(o=>o.setName("member").setDescription("Member").setRequired(true)),
 new SlashCommandBuilder().setName("lock").setDescription("Lock this channel.").setDefaultMemberPermissions(PermissionFlagsBits.ManageChannels).addStringOption(o=>o.setName("reason").setDescription("Reason")),
 new SlashCommandBuilder().setName("unlock").setDescription("Unlock this channel.").setDefaultMemberPermissions(PermissionFlagsBits.ManageChannels)
].map(c=>c.toJSON());
client.once("ready",async()=>{
 console.log("[BeachPvP] Online as "+client.user.tag);
 try{const rest=new REST({version:"10"}).setToken(token);if(cfg.guild)await rest.put(Routes.applicationGuildCommands(client.user.id,String(cfg.guild)),{body:commands});else await rest.put(Routes.applicationCommands(client.user.id),{body:commands});console.log("[BeachPvP] Registered "+commands.length+" commands.");}
 catch(e){console.error("[BeachPvP] Command registration failed:",e);}
});
client.on("guildMemberAdd",async m=>{await log(m.guild,{embeds:[em("Member joined",m.toString()+" • "+m.user.tag,true)]});if(cfg.welcome){const c=await m.guild.channels.fetch(String(cfg.welcome)).catch(()=>null);if(c&&c.isTextBased())await c.send({embeds:[em("Welcome to BeachPvP!","Welcome "+m+"! Read the rules and enjoy your stay.")]});}});
client.on("guildMemberRemove",m=>log(m.guild,{embeds:[em("Member left",m.user.tag+" • "+m.id,true)]}));
client.on("messageDelete",m=>{if(m.guild&&!m.author?.bot)log(m.guild,{embeds:[em("Message deleted","Author: "+(m.author||"Unknown")+"\nChannel: "+m.channel+"\n"+(m.content||"No text"))]});});
client.on("messageUpdate",(a,b)=>{if(a.guild&&!a.author?.bot&&a.content!==b.content)log(a.guild,{embeds:[em("Message edited","Author: "+a.author+"\nChannel: "+a.channel+"\nBefore: "+(a.content||"").slice(0,500)+"\nAfter: "+(b.content||"").slice(0,500))]});});
client.on("interactionCreate",async i=>{
 try{
  if(i.isButton()){
   if(i.customId==="panel:ticket")return openTicket(i);
   if(i.customId==="ticket:close")return closeTicket(i);
   if(i.customId==="panel:apply")return i.showModal(new ModalBuilder().setCustomId("modal:apply").setTitle("BeachPvP Staff Application").addComponents(row(input("mc","Minecraft username",TextInputStyle.Short,16)),row(input("age","Age",TextInputStyle.Short,3)),row(input("role","Role applying for",TextInputStyle.Short,60)),row(input("why","Why should we choose you?",TextInputStyle.Paragraph,900))));
   if(i.customId==="panel:partner")return i.showModal(new ModalBuilder().setCustomId("modal:partner").setTitle("BeachPvP Partnership").addComponents(row(input("name","Community name",TextInputStyle.Short,80)),row(input("invite","Permanent invite link",TextInputStyle.Short,200)),row(input("members","Approximate member count",TextInputStyle.Short,20)),row(input("details","Tell us about your community",TextInputStyle.Paragraph,800))));
   if(i.customId==="panel:suggest")return i.showModal(new ModalBuilder().setCustomId("modal:suggest").setTitle("BeachPvP Suggestion").addComponents(row(input("idea","Your suggestion",TextInputStyle.Paragraph,1500))));
   if(i.customId==="vote:up"||i.customId==="vote:down"){await i.reply({content:"Vote added.",ephemeral:true});return i.message.react(i.customId==="vote:up"?"👍":"👎");}
  }
  if(i.isModalSubmit()){
   const type=i.customId.split(":")[1],field=k=>i.fields.getTextInputValue(k);
   const target={apply:cfg.applications,partner:cfg.partnerships,suggest:cfg.suggestions}[type];
   const ch=target?await i.guild?.channels.fetch(String(target)).catch(()=>null):null;
   if(type==="suggest"&&(!ch||!ch.isTextBased()))return answer(i,{content:"Suggestions channel is not configured.",ephemeral:true});
   if(ch&&ch.isTextBased()){
    let title,desc;
    if(type==="apply"){title="New staff application";desc="Applicant: "+i.user+"\nMinecraft: "+field("mc")+"\nAge: "+field("age")+"\nRole: "+field("role")+"\n\n"+field("why");}
    if(type==="partner"){title="Partnership request";desc="Submitted by: "+i.user+"\nCommunity: "+field("name")+"\nInvite: "+field("invite")+"\nMembers: "+field("members")+"\n\n"+field("details");}
    if(type==="suggest"){title="💡 Community suggestion";desc=field("idea")+"\n\nSubmitted by "+i.user;const msg=await ch.send({embeds:[em(title,desc)],components:[row(new ButtonBuilder().setCustomId("vote:up").setLabel("Upvote").setStyle(ButtonStyle.Success),new ButtonBuilder().setCustomId("vote:down").setLabel("Downvote").setStyle(ButtonStyle.Danger))]});db.prepare("INSERT OR REPLACE INTO suggestions(message_id,guild_id,author_id) VALUES(?,?,?)").run(msg.id,i.guild.id,i.user.id);return answer(i,{content:"Suggestion submitted: "+msg.url,ephemeral:true});}
    await ch.send({embeds:[em(title,desc,type==="partner")]});
   }
   return answer(i,{content:type==="apply"?"Application submitted.":"Partnership request submitted.",ephemeral:true});
  }
  if(!i.isChatInputCommand())return;
  const n=i.commandName,g=i.guild,member=i.member,target=i.options.getMember("member"),reason=i.options.getString("reason")||"No reason provided";
  if(n==="setup"){await i.channel.send({embeds:[em("☀ BeachPvP • Community","Open a ticket, apply for staff, request a partnership or submit a suggestion.")],components:[row(new ButtonBuilder().setCustomId("panel:ticket").setLabel("Support ticket").setEmoji("🎫").setStyle(ButtonStyle.Primary),new ButtonBuilder().setCustomId("panel:apply").setLabel("Staff application").setEmoji("📝").setStyle(ButtonStyle.Success),new ButtonBuilder().setCustomId("panel:partner").setLabel("Partnership").setEmoji("🤝").setStyle(ButtonStyle.Secondary),new ButtonBuilder().setCustomId("panel:suggest").setLabel("Suggestion").setEmoji("💡").setStyle(ButtonStyle.Primary))]});return answer(i,{content:"Panel posted.",ephemeral:true});}
  if(n==="close")return closeTicket(i);
  if(n==="warn"){if(!target||target.user.bot||target.id===i.user.id||(target.roles.highest.comparePositionTo(member.roles.highest)>=0&&g.ownerId!==i.user.id))return answer(i,{content:"You cannot warn that member.",ephemeral:true});db.prepare("INSERT INTO warnings(guild_id,user_id,moderator_id,reason) VALUES(?,?,?,?)").run(g.id,target.id,i.user.id,reason.slice(0,500));await answer(i,{embeds:[em("⚠️ Member warned",target+"\nReason: "+reason)]});await target.send({embeds:[em("You received a warning","Server: "+cfg.server+"\nReason: "+reason)]}).catch(()=>{});return log(g,{embeds:[em("Moderation • Warn",target+" warned by "+i.user+"\nReason: "+reason)]});}
  if(n==="warnings"){const rows=db.prepare("SELECT id,reason,moderator_id FROM warnings WHERE guild_id=? AND user_id=? ORDER BY id DESC LIMIT 10").all(g.id,target.id);return answer(i,{embeds:[em("Warnings • "+target,rows.map(r=>"#"+r.id+" • "+r.reason+" — <@"+r.moderator_id+">").join("\n")||"No saved warnings.")],ephemeral:true});}
  if(["timeout","kick","ban"].includes(n)){if(!target||(target.roles.highest.comparePositionTo(member.roles.highest)>=0&&g.ownerId!==i.user.id))return answer(i,{content:"That member has an equal or higher role.",ephemeral:true});if(n==="timeout")await target.timeout(i.options.getInteger("minutes")*60000,reason);if(n==="kick")await target.kick(reason);if(n==="ban")await target.ban({reason});await answer(i,{content:n==="timeout"?target+" timed out.":target+" "+n+"ed."});return log(g,{embeds:[em("Moderation • "+n,target+" "+n+" by "+i.user+"\n"+reason)]});}
  if(n==="purge"){await i.deferReply({ephemeral:true});const deleted=await i.channel.bulkDelete(i.options.getInteger("amount"),true);await i.editReply("Deleted "+deleted.size+" messages.");return log(g,{embeds:[em("Messages purged",i.user+" deleted "+deleted.size+" messages in "+i.channel)]});}
  if(n==="announce"){const ch=i.options.getChannel("channel")||i.channel;await ch.send({embeds:[em(i.options.getString("title"),i.options.getString("message"))]});return answer(i,{content:"Announcement sent to "+ch+".",ephemeral:true});}
  if(n==="embed")return answer(i,{embeds:[em(i.options.getString("title"),i.options.getString("description"),i.options.getBoolean("cyan")||false)]});
  if(n==="suggest")return i.showModal(new ModalBuilder().setCustomId("modal:suggest").setTitle("BeachPvP Suggestion").addComponents(row(input("idea","Your suggestion",TextInputStyle.Paragraph,1500))));
  if(n==="poll"){const msg=await i.channel.send({embeds:[em("📊 BeachPvP Poll",i.options.getString("question"))]});await msg.react("👍");await msg.react("👎");return answer(i,{content:"Poll created.",ephemeral:true});}
  if(n==="serverinfo")return answer(i,{embeds:[em(g.name+" • Server Info","Members: "+g.memberCount+"\nChannels: "+g.channels.cache.size+"\nRoles: "+g.roles.cache.size+"\nCreated: <t:"+Math.floor(g.createdTimestamp/1000)+":D>")]});
  if(n==="userinfo"){const u=i.options.getUser("member"),m=await g.members.fetch(u.id).catch(()=>null);return answer(i,{embeds:[em("User Info • "+u.tag,"ID: "+u.id+"\nJoined: "+(m?.joinedTimestamp?"<t:"+Math.floor(m.joinedTimestamp/1000)+":R>":"Unknown")+"\nCreated: <t:"+Math.floor(u.createdTimestamp/1000)+":R>\nTop role: "+(m?.roles.highest||"Unknown"))]});}
  if(n==="lock"||n==="unlock"){await i.channel.permissionOverwrites.edit(g.roles.everyone,{SendMessages:n==="lock"?false:null},{reason:i.options.getString("reason")||"Updated by staff"});return answer(i,{embeds:[em(n==="lock"?"🔒 Channel locked":"🔓 Channel unlocked",n==="lock"?(i.options.getString("reason")||"Locked by staff"):"This channel is open again.")]});}
 }catch(e){console.error("[BeachPvP] Interaction error:",e);await answer(i,{content:"Command failed. Check the bot console.",ephemeral:true}).catch(()=>{});}
});
client.on("error",e=>console.error("[BeachPvP] Client error:",e));
process.on("unhandledRejection",e=>console.error("[BeachPvP] Unhandled rejection:",e));
client.login(token);
