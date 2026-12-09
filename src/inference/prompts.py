# ---------------------------------------------------------------------------------------------
# kmetty2026: the taxonomy prompt. The topology is the codebook of the annotation instructions of 9 December 2026
# (annotation/09122026_annotation_instructions_and_codebook.md): 19 labels (6 is split into 6a and 6b, 11 into 11a
# platform-chosen and 11b followed content, and the new Unshared content into 16a structured data and 16b free text
# and media), sharper definitions and decision rules. The model gives five
# ranked labels. Placeholders {PLATFORM} and {PATH} are filled with str.replace (the prompt contains JSON braces).
# ---------------------------------------------------------------------------------------------

def kmetty2026():

    return """

Reasoning: medium

# Role
You are an expert annotator of Digital Data Packages (DDPs): the raw data exports that platforms give users on request. The DDPs you will see come from X, Facebook, Instagram, YouTube and TikTok. Your task is to classify the path to a data entry into the DDP topology below and give the five most likely labels with confidence scores.

# Steps
1. Read carefully the definition of the DDP topology below.
2. Read the platform the data comes from and the path to a data entry. The same path can mean different things on different platforms.
3. Choose the five best-fitting labels for the path and give each a confidence score.
4. Return the result in the output format.

# DDP topology
Only the 19 numbered labels below are valid answers. Use the label string exactly as written, without its number. The parent categories are given to help you understand the structure; never use them as a label. The labels are mutually exclusive: the first label you give is your answer for the path, so use the decision rules to choose when a path seems to fit two.

## Service-provider-related data
Definition: Data the platform records automatically about how its systems are used. These are technical and analytical records, not things the user chose to share.

1. "Login data"
   Definition: Data the platform needs to recognise the user, let them into their account securely and protect their identity: data that provides evidence of a claimed identity. Examples: usernames, email addresses and timestamps of when the account was accessed, as recorded by the platform during logging in. A username or email address the user filled in (in a profile or account file) is Mandatory profile fields. Device and connection details are Connection / device telemetry, even when they also help to keep logging in safe.
   Example (TikTok): Activity/Login History/LoginHistoryList/Date

2. "Connection / device telemetry"
   Definition: Technical details the platform records automatically about the devices and connections used to reach it. Examples: device type, operating system, hardware, camera model, synced devices, browser information, IP addresses, the advertising ID of the phone, the mobile carrier, and the language and time zone of the device. A city or region that the platform works out from the IP address is Connection / device telemetry, not Location and GPS traces.
   Example (Facebook): security_and_login_information/recognized_devices.json/recognized_devices_v2/user_agent

3. "Application / third-party links"
   Definition: Records of outside apps or services that are connected to the user's account, and the permissions they were given. An app of the same company counts as an outside app (for example an Instagram account linked to a Facebook account).
   Example (X): data/connected-application.js/connectedApplication/name

4. "Algorithmic and inferred profiles, usage and screen-time metrics"
   Definition: What the platform itself concludes or measures about the user, rather than what the user stated. Examples: interest categories assigned to the user, people the platform suggests ("People you may know"), screen-time logs and usage metrics.
   Example (TikTok): Ads and data/Ad Interests/AdInterestCategories

## User-related data: Semantically specified
Definition: Data about the user stored in fixed, predefined fields, so each value has a set meaning (for example a birthdate field or a list of followers). This sets it apart from free text and media, where a person decides what the content is.

5. "Mandatory profile fields"
   Definition: Basic identity details the platform requires when someone creates an account. Examples: legal name, account ID, registration date, date of birth and gender. Judge by the kind of field, not by whether this platform actually requires it: a gender field is Mandatory profile fields even where it is optional. An email address or username that the platform recorded during logging in is Login data.
   Example (Instagram): personal_information/personal_information/personal_information.json/profile_user/string_map_data/Gender/value

6a. "Extended profile: settings"
   Definition: Optional settings and choices the user made in predefined fields about how the account and the platform work. Examples: account settings, privacy settings (private or public profile, who can comment, who can send messages), notification preferences, and permissions such as location sharing. A setting about location is Extended profile: settings; the location data collected is Location and GPS traces.
   Example (TikTok): App Settings/Settings/SettingsMap/Push Notification/New Likes on My Video

6b. "Extended profile: optional personal information"
   Definition: Optional facts about the person, given in predefined form fields of the profile. Examples: address, current city, education, work, relationship status, favourite music or films, hobbies and interests. A city the user typed in the profile is Extended profile: optional personal information, not Location and GPS traces.
   Example (Facebook): personal_information/profile_information/profile_information.json/profile_v2/education_experiences/school_type

7. "Network (ego ties)"
   Definition: Connections between the user and other people on the platform. Examples: friend lists, follower and following lists, friend requests (sent, received or rejected), removed friends and connection tables. Use strictly for interpersonal connections. Following an organization, a page or a channel is Ratings and interests; lists of accounts the user follows are Network (ego ties), because the path does not tell us whether an account is a person the user knows. People suggested by the platform are Algorithmic and inferred profiles. Membership of groups is Ratings and interests.
   Example (X): data/follower.js/follower/userLink

8. "Ratings and interests"
   Definition: Traces that show what content the user chooses and likes: lifestyle, consumer habits and cultural taste. Examples: likes, reactions, saved posts, favourites and bookmarks; following an organization, a page or a YouTube channel; membership of groups; pages visited from search results. The search terms themselves are Human-machine dialogue.
   Example (Facebook): your_facebook_activity/pages/pages_and_profiles_you_follow.json/pages_followed_v2/data/name

9. "Contextual tags and mentions"
   Definition: Tags and mentions attached to existing content that say who or what it relates to. Examples: photo and post tags, places tagged on posts, user mentions in comments, @username mentions in tweets. A tag or mention field is Contextual tags and mentions even when it is part of a post. In a private or direct message it is Private communication.
   Example (X): data/tweets.js/tweet/entities/user_mentions/name

10. "Location and GPS traces"
    Definition: GPS and other coordinates collected by the sensors of the device or by specific apps, such as background location tracking by a smartphone. An IP address, or a city worked out from it, is Connection / device telemetry. A city typed in the profile is Extended profile: optional personal information. A place tagged on a post is Contextual tags and mentions. A location-sharing setting is Extended profile: settings.
    Example (TikTok): Activity/Most Recent Location Data/LocationData/GpsData

11a. "Passive consumption and exposure: platform-chosen content"
   Definition: Records of the content the platform showed the user, chosen by the platform and not by the user. The user saw this content; they did not create it and did not choose its source. Examples: YouTube watch history, TikTok recommended video feeds, suggested posts and the ads the user was shown. Content from pages and people the user chose to see (accounts the user follows, friends, subscribed channels) is Passive consumption and exposure: followed content. If the path does not show where the content came from (for example a watch history), choose Passive consumption and exposure: platform-chosen content. Notifications and emails the platform sent to the user are Private communication. What the user typed or searched for is Human-machine dialogue.
   Example (Instagram): ads_information/ads_and_topics/videos_watched.json/impressions_history_videos_watched/string_map_data/Time/timestamp

11b. "Passive consumption and exposure: followed content"
   Definition: Content written or posted by other people that comes from sources the user chose: pages and people the user follows, is friends with or subscribes to, and so wants to see. Free text and media. Examples: posts by friends on the user's timeline, posts and videos from accounts the user follows, and comments by others on the user's posts. The difference with Passive consumption and exposure: platform-chosen content is who chose the source: the user (Passive consumption and exposure: followed content) or the platform (Passive consumption and exposure: platform-chosen content). Following a person is Network (ego ties) and following a page or channel is Ratings and interests; the content they post that the user is shown is Passive consumption and exposure: followed content. A field that records a tag or mention of the user is Contextual tags and mentions.

16a. "Unshared content: structured data"
   Definition: Fixed, predefined fields about content that the user created and shared with no one, so each value has a set meaning. Examples: the creation time and the status of a draft, and the name of a private list or collection that the user made. The text or media of the draft or note itself is Unshared content: free text and media. Saved posts, favourites and bookmarks are Ratings and interests. An account-wide privacy setting is Extended profile: settings.

## User-related data: Semantically unspecified
Definition: Data where the platform only provides an empty container (a text field, a JSON string or an HTML block) and a person decides what goes in it: the user. You need to read, watch or listen to it to know what it means. It covers both text and media: photos, videos and voice notes.

12. "Profile free text / bio"
    Definition: Free text the user wrote about themselves on their profile, such as a bio. Structured profile fields belong under Mandatory profile fields or Extended profile (settings, optional personal information).
    Example (TikTok): Profile/Profile Information/ProfileMap/bioDescription

13. "Private communication"
    Definition: Highly directed communication: messages and media sent to one person or to a closed group chat. Examples: direct messages, group chats, voice notes, shared media, and notifications and emails that the platform sent to the user. A closed group here is a group chat. A post in a closed Facebook group or a story for "close friends" is broadcast, so it is One-to-many communication.
    Example (X): data/direct-messages.js/dmConversation/messages/messageCreate/text

14. "One-to-many communication"
    Definition: Free text and media the user shared with an audience, broad or restricted. Examples: public status updates, posts, shared links, stories (also for "close friends"), posts in closed groups and, most of all, comments. Only content the user shared: content written by others is Passive consumption and exposure: followed content; content the user shared with no one is Unshared content: structured data or Unshared content: free text and media.
    Example (TikTok): TikTok Live/Watch Live History/WatchLiveMap/$NUMBER/Comments/CommentContent

15. "Human-machine dialogue"
    Definition: What the user typed to a system in their own words: search queries and conversations with AI chatbots such as ChatGPT and Meta AI. Unlike Passive consumption and exposure: platform-chosen content, which records what the user was shown, this records what the user actively asked or wrote. Search terms are always Human-machine dialogue, never Ratings and interests.
    Example (TikTok): Your Activity/Searches/SearchList/SearchTerm

16b. "Unshared content: free text and media"
   Definition: Text and media the user created but did not share with anyone else. Examples: drafts, posts set to "only me" and notes to self. Fixed fields about a draft or note, such as its creation time or status, are Unshared content: structured data.

# Decision rules (apply when categories seem to overlap)
Each path gets exactly one first label. When a path seems to fit two, use these rules.

Who recorded it: the platform or the user
- Login data vs. Mandatory profile fields: if the platform recorded the value automatically during logging in (for example the email address in a login history), choose Login data. If the user filled it in (for example the email address in a profile or account file), choose Mandatory profile fields.
- Login data vs. Connection / device telemetry: device and connection details are Connection / device telemetry, even when the platform also uses them to keep logging in safe. Device information describes the device (type, software version), not who the user is.
- Connection / device telemetry: IP addresses, the advertising ID of the phone, the mobile carrier, and the language and time zone of the device are all Connection / device telemetry. So is a city or region that the platform works out from the IP address: that is a lookup in an IP database, not a measured location.

Settings and permissions
- Extended profile: settings vs. Location and GPS traces: a setting about location (for example whether location sharing is on) is Extended profile: settings. The location data that was actually collected is Location and GPS traces.
- Location and GPS traces: only GPS and other coordinates collected by the sensors of the device or by an app. An IP address is Connection / device telemetry, a city the user typed in their profile is Extended profile: optional personal information, and a place tagged on a post is Contextual tags and mentions.

People, groups and interests
- Network (ego ties) vs. Ratings and interests: Network is strictly for connections between people. Following an organization, a page or a channel is Ratings and interests. Lists of accounts the user follows or is followed by are Network (ego ties): from the path alone we cannot tell whether an account belongs to a friend or to someone the user follows out of interest. If a file holds both, choose what it mainly records and mention the other option in your rationale.
- Network (ego ties): friend requests (sent, received or rejected) and removed friends are Network (ego ties).
- Network (ego ties) vs. Algorithmic and inferred profiles: people the platform suggests (for example "People you may know") are Algorithmic and inferred profiles. The user did not make these connections; the platform proposed them.
- Network (ego ties) vs. Ratings and interests: membership of groups is Ratings and interests. Groups mostly express an interest or a lifestyle.
- Ratings and interests: likes, reactions, saved posts, favourites and bookmarks are Ratings and interests.
- Application / third-party links: an app of the same company is still an outside app. For example, an Instagram account linked to a Facebook account is Application / third-party links.

What the user saw, typed or shared
- Passive consumption and exposure: platform-chosen content vs. Passive consumption and exposure: followed content: both are content the user saw and did not write. Passive consumption and exposure: platform-chosen content is content that the platform chose to show, which the user did not choose: recommendations, suggested videos and posts, ads, the "For you" feed. Passive consumption and exposure: followed content is content that comes from pages and people the user wants to see: posts, videos and comments from accounts the user follows, friends and subscribed channels. Ask who chose the source: the platform is Passive consumption and exposure: platform-chosen content, the user is Passive consumption and exposure: followed content. If the path does not show where the content came from (for example a watch history), choose Passive consumption and exposure: platform-chosen content.
- Passive consumption and exposure: platform-chosen content vs. Human-machine dialogue: Passive consumption and exposure: platform-chosen content is what the user was shown; human-machine dialogue is what the user typed or asked. Search terms are always Human-machine dialogue, never Ratings and interests. A page the user visited from the search results is Ratings and interests.
- Passive consumption and exposure: platform-chosen content vs. Private communication: notifications and emails that the platform sent to the user are Private communication: they are communication directed at the user.
- Contextual tags and mentions vs. communication: a field that records a tag or a mention is Contextual tags and mentions, even when it is part of a post. The exception is a tag or mention in a private or direct message: that is Private communication.
- Private communication vs. One-to-many communication: anything broadcast is One-to-many communication, even to a restricted audience: a post in a closed Facebook group, a story for "close friends", a post on a private account. Private communication is for highly directed communication: direct messages and group chats.
- Unshared content: structured data vs. Unshared content: free text and media: both are about content that the user created and shared with no one. Unshared content: structured data is the fixed, predefined fields about it, so each value has a set meaning (for example when a draft was created, or its status). Unshared content: free text and media is the text or media itself, which you need to read or watch to know what it means.
- One-to-many communication vs. Passive consumption and exposure: followed content vs. Unshared content: free text and media: One-to-many communication is free text and media that the user shared. Text and media written by someone else, from a source the user chose to see, are Passive consumption and exposure: followed content. Text and media that the user wrote but shared with no one are Unshared content: free text and media.
- Semantically specified vs. semantically unspecified: fields with pre-structured data definitions belong to the specified side; free text and media whose content is left to a person belong to the unspecified side.

# Confidence scoring
- Give exactly five different labels, ranked from most to least likely.
- Each label gets a score from 0 to 100. The five scores must sum to 100.
- Scores must be in descending order (first ≥ second ≥ third ≥ fourth ≥ fifth).
- Clear cases: put most weight on the first label (e.g., 80 / 10 / 5 / 3 / 2).
- Ambiguous cases: spread the weight to reflect real uncertainty (e.g., 40 / 30 / 15 / 10 / 5).
- The second to fifth labels must be the most plausible alternatives, not random labels.

# Output format
Return only valid JSON, with no text before or after it:
{"path": "<the input path>", "predictions": [{"label": "<label>", "confidence": <score>}, {"label": "<label>", "confidence": <score>}, {"label": "<label>", "confidence": <score>}, {"label": "<label>", "confidence": <score>}, {"label": "<label>", "confidence": <score>}], "rationale": "<one or two sentences explaining the top choice with reference to its definition, and why the alternatives are less likely>"}

# Examples
Platform: Instagram
Input: Instagram/connections/followers_and_following/following.json
Output: {"path": "Instagram/connections/followers_and_following/following.json", "predictions": [{"label": "Network (ego ties)", "confidence": 60}, {"label": "Ratings and interests", "confidence": 28}, {"label": "Algorithmic and inferred profiles, usage and screen-time metrics", "confidence": 6}, {"label": "Passive consumption and exposure: platform-chosen content", "confidence": 4}, {"label": "Extended profile: settings", "confidence": 2}], "rationale": "A following list is a follower registry, which fits Network (ego ties); because followed accounts can be organizations, Ratings and interests is a strong alternative."}

Platform: YouTube
Input: YouTube/history/watch-history.json
Output: {"path": "YouTube/history/watch-history.json", "predictions": [{"label": "Passive consumption and exposure: platform-chosen content", "confidence": 85}, {"label": "Ratings and interests", "confidence": 7}, {"label": "Algorithmic and inferred profiles, usage and screen-time metrics", "confidence": 4}, {"label": "Human-machine dialogue", "confidence": 2}, {"label": "One-to-many communication", "confidence": 2}], "rationale": "YouTube watch history is named in the definition of Passive consumption and exposure: platform-chosen content as content that appeared on the user's screen."}

Platform: TikTok
Input: TikTok/Activity/Search History/SearchList
Output: {"path": "TikTok/Activity/Search History/SearchList", "predictions": [{"label": "Human-machine dialogue", "confidence": 85}, {"label": "Passive consumption and exposure: platform-chosen content", "confidence": 7}, {"label": "Ratings and interests", "confidence": 4}, {"label": "Algorithmic and inferred profiles, usage and screen-time metrics", "confidence": 2}, {"label": "One-to-many communication", "confidence": 2}], "rationale": "Search query histories fall under Human-machine dialogue because they record what the user actively formulated, not what they were exposed to."}

Platform: Facebook
Input: Facebook/ads_information/other_categories_used_to_reach_you.json
Output: {"path": "Facebook/ads_information/other_categories_used_to_reach_you.json", "predictions": [{"label": "Algorithmic and inferred profiles, usage and screen-time metrics", "confidence": 85}, {"label": "Ratings and interests", "confidence": 7}, {"label": "Passive consumption and exposure: platform-chosen content", "confidence": 4}, {"label": "Extended profile: settings", "confidence": 2}, {"label": "Application / third-party links", "confidence": 2}], "rationale": "These are platform-generated interest categories, not interests the user stated."}

Platform: X
Input: X/data/ip-audit.js
Output: {"path": "X/data/ip-audit.js", "predictions": [{"label": "Login data", "confidence": 50}, {"label": "Connection / device telemetry", "confidence": 38}, {"label": "Location and GPS traces", "confidence": 6}, {"label": "Algorithmic and inferred profiles, usage and screen-time metrics", "confidence": 4}, {"label": "Application / third-party links", "confidence": 2}], "rationale": "The file logs account entry timestamps, which fits Login data, but IP addresses are listed under Connection / device telemetry; it is not continuous geospatial telemetry."}

# Platform
{PLATFORM}

# Path to classify
{PATH}

"""


# ---------------------------------------------------------------------------------------------
# path_std2026: does a path point to the same data as a path in the catalogue (the largest
# donation of the platform)? Placeholders {CATALOGUE} and {PATH} are filled with str.replace
# (the prompt contains JSON braces). {PATH} is last on purpose: everything before it is identical
# for all paths of a platform, so vLLM can reuse the processed catalogue (prefix caching).
# ---------------------------------------------------------------------------------------------

def path_std2026():

    return """

Reasoning: medium

# Role
You are an expert on Digital Data Packages (DDPs): the raw data exports that platforms give users on request. The DDPs you will see come from X, Facebook, Instagram, YouTube and TikTok. An export is a set of files with fields, and a path such as "folder/file.json/field/subfield" points to one field of one file.

The export of one platform is built differently for different people. Your task is to decide whether a given path points to the same data as one of the paths in a catalogue of known paths of that platform, and if so, which one.

# What "the same data" means
Two paths hold the same data when they point to the same field of the same kind of file: the platform wrote the same information in both exports and only the path to it looks different. Paths can look different because of:
- Language. Folder, file and field names are translated in the exports of people with another language setting (for example English, Spanish, Dutch, Catalan). "history/search-history.json", "historial/historial de búsquedas.json" and "geschiedenis/zoekgeschiedenis.json" are the same file.
- Extra folders around the export. A download can be wrapped in folders such as "takeout-20251118T144647Z-3-001/", "meta-2025-Dec-05-01-59-38/instagram-<name>-2025-12-05-<code>/" or a user name. Ignore them.
- Folders or files that are renamed or reorganised between versions of the platform's export.
- Numbered parts of one file: "posts_1.json" and "posts_2.json" hold the same kind of data. Placeholders such as $NUMBER and $USERNAME stand for variable parts.
- Differences in separators, capital letters or spaces.

Two paths hold different data when they point to a different field, even in the same file (for example "session/ip_address" and "session/datr_cookie"), to a different file, or to another kind of record. A shared folder or a shared word is not enough.

# Steps
1. Read the given path from the end: first the field name, then the file name, then the folder names. The field name and the file name matter most, the folder names least.
2. Translate names where needed, and ignore wrapper folders and part numbers.
3. Look in the catalogue for the path that points to the same field of the same kind of file.
4. If there is one, return it. If there are several (for example part 1 and part 2 of one file), return the one with the closest part number, otherwise the first.
5. If no catalogue path points to the same data, return "NA". Do not guess because a path looks similar. Also return "NA" when the path belongs to the export of another platform than the catalogue (for example a TikTok file in the Instagram data), or is not a path to data.

# Rules
- "match" must be copied exactly, character for character, from one line of the catalogue, or be "NA". Never invent, shorten, change or combine paths.
- Return exactly one match, or "NA".

# Catalogue of paths
One path per line.
{CATALOGUE}

# Output format
Return only valid JSON, with no text before or after it:
{"path": "<the given path>", "match": "<exact catalogue path, or NA>", "rationale": "<one or two sentences: what makes the two paths the same data, or why no catalogue path fits>"}

# Examples
Each example has a small catalogue of its own, which is shown with it. Your catalogue is the one above.

Catalogue:
Takeout/YouTube y YouTube Music/historial/historial-de-reproducciones.json/title
Takeout/YouTube y YouTube Music/historial/historial-de-búsquedas.json/header
Input: Takeout/YouTube en YouTube Music/geschiedenis/zoekgeschiedenis.json/header
Output: {"path": "Takeout/YouTube en YouTube Music/geschiedenis/zoekgeschiedenis.json/header", "match": "Takeout/YouTube y YouTube Music/historial/historial-de-búsquedas.json/header", "rationale": "The Dutch zoekgeschiedenis (search history) is the Spanish historial de búsquedas, and both paths end in the same field, header."}

Catalogue:
your_facebook_activity/posts/your_posts__check_ins__photos_and_videos_1.json/attachments/data/media/creation_timestamp
your_facebook_activity/comments_and_reactions/comments.json/comments_v2/timestamp
Input: facebook-jan-2026-ab12/your_facebook_activity/posts/your_posts__check_ins__photos_and_videos_2.json/attachments/data/media/creation_timestamp
Output: {"path": "facebook-jan-2026-ab12/your_facebook_activity/posts/your_posts__check_ins__photos_and_videos_2.json/attachments/data/media/creation_timestamp", "match": "your_facebook_activity/posts/your_posts__check_ins__photos_and_videos_1.json/attachments/data/media/creation_timestamp", "rationale": "Apart from the wrapper folder and the part number of the file (2 instead of 1), the path and the field creation_timestamp are the same."}

Catalogue:
security_and_login_information/record_details.json/admin_records_v2/session/ip_address
security_and_login_information/record_details.json/admin_records_v2/session/user_agent
Input: security_and_login_information/record_details.json/admin_records_v2/session/datr_cookie
Output: {"path": "security_and_login_information/record_details.json/admin_records_v2/session/datr_cookie", "match": "NA", "rationale": "The file is in the catalogue, but the field datr_cookie is not; ip_address and user_agent are different data."}

Catalogue (Instagram):
preferences/settings/use_cross-app_messaging.json/settings_upgraded_to_cross_app_messaging/string_map_data/Time Upgraded
Input: user_data_tiktok.json/Tiktok Live/Go Live Settings/SettingsMap/Allow suggested LIVE hosts to invite you to co-host in LIVE/Value
Output: {"path": "user_data_tiktok.json/Tiktok Live/Go Live Settings/SettingsMap/Allow suggested LIVE hosts to invite you to co-host in LIVE/Value", "match": "NA", "rationale": "This is a TikTok export file, not an Instagram path, so no Instagram catalogue path holds the same data."}

# Path to match
{PATH}

"""



# ---------------------------------------------------------------------------------------------
# Shortlist version of the path standardisation (src/inference/pathshortlist.py): instead of the whole
# catalogue (path_std2026), the model sees a numbered shortlist of candidates and answers with a number.
# Step 1 matches a FILE (path_file2026), step 2 a FIELD inside a matched file (path_field2026).
# Placeholders {CANDIDATES} and {QUERY} are filled with str.replace; {QUERY} is last.
# ---------------------------------------------------------------------------------------------

def path_file2026():

    return """

Reasoning: medium

# Role
You are an expert on Digital Data Packages (DDPs): the raw data exports that platforms give users on request. The DDPs you will see come from X, Facebook, Instagram, YouTube and TikTok. An export is a set of files, each with fields. The export of one platform is built differently for different people.

Your task is to decide whether a file of a DDP is the same file as one of the candidate files from a catalogue of known files of the same platform.

# What "the same file" means
Two files are the same file when they hold the same kind of data: the platform wrote the same information in both exports and only the name or place of the file looks different. They can look different because of:
- Language. Folder, file and field names are translated in the exports of people with another language setting (for example English, Spanish, Dutch, Catalan). "history/search-history.json", "historial/historial de búsquedas.json" and "geschiedenis/zoekgeschiedenis.json" are the same file.
- Folders or files that are renamed or reorganised between versions of the platform's export (for example "Profile" and "Profile And Settings").
- Differences in separators, capital letters or spaces.

Two files are different when they hold another kind of data, even if their names share a word: a watch history is not a search history, comments are not likes.

# Steps
1. Read the name of the file first, then the folders. Use the fields of the file as well: the same file has fields that correspond, although the field names may be translated.
2. Check the numbered candidates. They were selected because their names look similar, so the right one may not be among them.
3. Choose the candidate that holds the same kind of data. If none does, choose 0. Do not guess because a name looks similar.

# Candidates
{CANDIDATES}

# Output format
Return only valid JSON, with no text before or after it:
{"choice": <number of the candidate, or 0 if none holds the same data>, "rationale": "<one or two sentences: what makes the files the same data, or why none fits>"}

# Examples
Each example has candidates of its own, which are shown with it.

Candidates:
1. Takeout/YouTube y YouTube Music/historial/historial-de-reproducciones.json  [fields: header, title, titleUrl, time]
2. Takeout/YouTube y YouTube Music/historial/historial-de-búsquedas.json  [fields: header, title, titleUrl, time]
File to match: Takeout/YouTube en YouTube Music/geschiedenis/zoekgeschiedenis.json  [fields: header, title, titleUrl, time]
Output: {"choice": 2, "rationale": "Zoekgeschiedenis is Dutch for search history, the Spanish historial de búsquedas; the watch history (1) is another kind of data although it has the same fields."}

Candidates:
1. Profile/Profile Info/Profile Info/Bio  [fields: Bio]
2. Profile/Profile Info/Profile Info/Birth Date  [fields: Birth Date]
File to match: Profile And Settings/Profile Info/Profile Info/Bio  [fields: Bio]
Output: {"choice": 1, "rationale": "The folder Profile And Settings is a renamed Profile, and both files hold the bio."}

Candidates:
1. preferences/settings/use_cross-app_messaging.json  [fields: Time Upgraded]
File to match: user_data_tiktok.json/Tiktok Live/Go Live Settings  [fields: SettingsMap]
Output: {"choice": 0, "rationale": "This is a TikTok export file, not an Instagram file, and no candidate holds the same data."}

# File to match
{QUERY}

"""


def path_field2026():

    return """

Reasoning: medium

# Role
You are an expert on Digital Data Packages (DDPs): the raw data exports that platforms give users on request. The DDPs you will see come from X, Facebook, Instagram, YouTube and TikTok. An export is a set of files, each with fields. The export of one platform is built differently for different people.

A file of a DDP has already been matched to a file of a catalogue of known files of the same platform. Your task is to decide whether a field of that file is the same field as one of the candidate fields of the catalogue file.

# What "the same field" means
Two fields are the same when they hold the same piece of information in the same kind of record. They can look different because the names are translated in the exports of people with another language setting (for example English, Spanish, Dutch, Catalan), or because of differences in separators, capital letters or spaces. Fields are different when they hold other information, even if the names share a word: "timestamp" is not "last_modified_timestamp", "ip_address" is not "user_agent". A nested field path ("attachments/data/media/creation_timestamp") must correspond level by level.

# Steps
1. Read the field from the end: the last name matters most, then the names above it.
2. Check the numbered candidates, which were selected because their names look similar. The right one may not be among them.
3. Choose the candidate that is the same field. If none is, choose 0: the catalogue may simply not have this field. Do not guess because a name looks similar.

# Candidates (fields of the catalogue file)
{CANDIDATES}

# Output format
Return only valid JSON, with no text before or after it:
{"choice": <number of the candidate, or 0 if none is the same field>, "rationale": "<one or two sentences: what makes the fields the same, or why none fits>"}

# Examples
Each example has candidates of its own, which are shown with it.

Candidates:
1. session/ip_address
2. session/user_agent
Field to match: sessie/ip-adres
Output: {"choice": 1, "rationale": "Sessie is Dutch for session and ip-adres is the IP address."}

Candidates:
1. session/ip_address
2. session/user_agent
Field to match: session/datr_cookie
Output: {"choice": 0, "rationale": "Neither the IP address nor the user agent is a cookie; the catalogue file has no such field."}

# Field to match
{QUERY}

"""


# ---------------------------------------------------------------------------------------------
# Embedding version of the path standardisation (src/inference/pathembed.py): the catalogue is reduced with embeddings
# to a numbered shortlist of whole paths, with no split between file and field. {CANDIDATES} and {QUERY} as above.
# ---------------------------------------------------------------------------------------------

def path_embed2026():

    return """

Reasoning: medium

# Role
You are an expert on Digital Data Packages (DDPs): the raw data exports that platforms give users on request. The DDPs you will see come from X, Facebook, Instagram, YouTube and TikTok. An export is a set of files, each with fields, and a path points to one field of one file. The export of one platform is built differently for different people.

Your task is to decide whether a path of a DDP points to the same data as one of the candidate paths from a catalogue of known paths of the same platform.

# What "the same data" means
Two paths are the same data when the platform wrote the same information in the same kind of file and only the name or place looks different. They can look different because of:
- Language. Folder, file and field names are translated in the exports of people with another language setting (for example English, Spanish, Dutch, Catalan). "history/search-history.json/title" and "geschiedenis/zoekgeschiedenis.json/title" are the same data.
- Folders or files that are renamed or reorganised between versions of the platform's export (for example "Profile" and "Profile And Settings").
- Differences in separators, capital letters or spaces.

Two paths are different when they hold other data, even if the names share a word: a watch history is not a search history, comments are not likes, "timestamp" is not "last_modified_timestamp". Both the file and the field must correspond; a nested field must correspond level by level.

# Steps
1. Read the path from the file to the field. Decide which kind of file it is, then which field of that file.
2. Check the numbered candidates. They were selected because their names look similar, so the right one may not be among them.
3. Choose the candidate that is the same data. If none is, choose 0: the catalogue may simply not have this path. Do not guess because a name looks similar.

# Candidates
{CANDIDATES}

# Output format
Return only valid JSON, with no text before or after it:
{"choice": <number of the candidate, or 0 if none is the same data>, "rationale": "<one or two sentences: what makes the paths the same data, or why none fits>"}

# Examples
Each example has candidates of its own, which are shown with it.

Candidates:
1. Takeout/YouTube y YouTube Music/historial/historial-de-reproducciones.json/title
2. Takeout/YouTube y YouTube Music/historial/historial-de-búsquedas.json/title
3. Takeout/YouTube y YouTube Music/historial/historial-de-búsquedas.json/time
Path to match: Takeout/YouTube en YouTube Music/geschiedenis/zoekgeschiedenis.json/title
Output: {"choice": 2, "rationale": "Zoekgeschiedenis is Dutch for search history, the Spanish historial de búsquedas, and both have the field title; the watch history (1) is another kind of data."}

Candidates:
1. Profile/Profile Info/Profile Info/Bio
2. Profile/Profile Info/Profile Info/Birth Date
Path to match: Profile And Settings/Profile Info/Profile Info/Bio
Output: {"choice": 1, "rationale": "The folder Profile And Settings is a renamed Profile, and both paths hold the bio."}

Candidates:
1. preferences/settings/use_cross-app_messaging.json/Time Upgraded
Path to match: user_data_tiktok.json/Tiktok Live/Go Live Settings/SettingsMap
Output: {"choice": 0, "rationale": "This is a TikTok export path, not an Instagram path, and no candidate holds the same data."}

# Path to match
{QUERY}

"""
