# Annotation instructions and codebook: DDP topology

*Version of 9 December 2026. It replaces the version of 3 December 2026.*

## What changed since the version of 3 December

- **Category 11 is split** into **11a. Passive consumption and exposure: platform-chosen content** and **11b. Passive consumption and exposure: followed content**. The difference is who chose the source of the content: the platform (11a) or the user (11b). 11b is the former category 16.
- **Unshared content** was 17 and is now **16**, and it is split in two: **16a. Unshared content: structured data** (fixed, predefined fields, under semantically specified) and **16b. Unshared content: free text and media** (under semantically unspecified). Categories 1 to 10 and 12 to 15 keep their numbers.
- **New decision rules** for 11a and 11b, and for 16a and 16b (see *Decision rules*), and the other rules that mention these categories are updated.

## The task

You will classify paths to data entries in Digital Data Packages (DDPs) from four platforms: X, Facebook, Instagram and TikTok. A language model annotates the same paths, so your labels can be compared with the model's.

The task has two parts, each ordered by platform. In part 1 the model's suggested labels are shown next to the paths; in part 2 you choose from the full list of labels only.

**When you are done**, download the CSV and email it to Nienke Visscher (nienke.visscher@bsc.es). For any questions, contact the same address.

Your progress is saved in this browser, so you can close the page and continue later.

## Steps

1. Read the path. Use every part of it: platform, folder names, file name and field names.
2. Choose the best fitting label. Hover over an option to see its definition.
3. If none of the suggested labels fits, choose **None of the above**. A table with all labels and their definitions appears; pick one there.
4. If the path does not give you enough information to decide, choose **I cannot decide** and explain why in the text box that appears.
5. Only if you chose **None of the above**: write a rationale of one or two sentences explaining why the label fits its definition and why none of the suggestions did. Otherwise no rationale is needed.

**One path, one label.** The categories are mutually exclusive: give every path exactly one label. If a path seems to fit two, use the decision rules below to choose.

## Overarching categories

The labels are grouped under three overarching categories. These explain the structure; they are never a label themselves.

- **Service-provider-related data:** data the platform records automatically about how its systems are used. These are technical and analytical records, not things the user chose to share.
- **User-related data: semantically specified:** data about the user stored in fixed, predefined fields, so each value has a set meaning (for example a birthdate field or a list of followers). This sets it apart from free text and media, where a person decides what the content is.
- **User-related data: semantically unspecified:** data where the platform only provides an empty container (a text field, a JSON string or an HTML block) and the user decides what goes in it. You need to read, watch or listen to it to know what it means. It covers both text and media: photos, videos and voice notes.

## Decision rules

Each rule names the categories it decides between. The rules for one category are also repeated under that category in the codebook.

**Who recorded it: the platform or the user**

- **Login data (1) or Mandatory profile fields (5):** if the platform recorded the value automatically during logging in (for example the email address in a login history), choose 1. If the user filled it in (for example the email address in a profile or account file), choose 5.
- **Login data (1) or Connection / device telemetry (2):** device and connection details are 2, even when the platform also uses them to keep logging in safe. Device information describes the device (type, software version), not who the user is.
- **Connection / device telemetry (2):** IP addresses, the advertising ID of the phone, the mobile carrier, and the language and time zone of the device are all 2. So is a city or region that the platform works out from the IP address: that is a lookup in an IP database, not a measured location and should therefore be kept in this category.

**Settings and permissions**

- **Extended profile: settings (6a) or Location and GPS traces (10):** a setting about location (for example whether location sharing is on) is 6a. The location data that was actually collected is 10.
- **Location and GPS traces (10):** only GPS and other coordinates collected by the sensors of the device or by an app. An IP address is 2, a city the user typed in their profile is 6b, and a place tagged on a post is 9.

**People, groups and interests**

- **Network (ego ties) (7) or Ratings and interests (8):** Network is strictly for connections between people. Following an organization, a page or a channel is 8. Lists of accounts the user follows or is followed by are 7: from the path alone we cannot tell whether an account belongs to a friend or to someone the user follows out of interest. If a file holds both, choose what it mainly records and mention the other in your rationale.
- **Network (ego ties) (7):** friend requests (sent, received or rejected) and removed friends are 7.
- **Network (7) or Algorithmic profiles (4):** people the platform suggests (for example "People you may know") are 4. The user did not make these connections; the platform proposed them.
- **Network (7) or Ratings and interests (8):** membership of groups is 8. Groups mostly express an interest or a lifestyle.
- **Ratings and interests (8):** likes, reactions, saved posts, favourites and bookmarks are 8.
- **Application / third-party links (3):** an app of the same company is still an outside app. For example, an Instagram account linked to a Facebook account is 3.

**What the user saw, typed or shared**

- **Passive consumption and exposure: platform-chosen content (11a) or Passive consumption and exposure: followed content (11b):** both are content the user saw and did not write. 11a is content that the platform chose to show, which the user did not choose: recommendations, suggested videos and posts, ads, the "For you" feed. 11b is content that comes from pages and people the user wants to see: posts, videos and comments from accounts the user follows, friends and subscribed channels. Ask who chose the source: the platform is 11a, the user is 11b. If the path does not show where the content came from (for example a watch history), choose 11a.
- **Passive consumption and exposure: platform-chosen content (11a) or Human-machine dialogue (15):** 11a is what the platform showed the user; 15 is what the user typed or asked. Search terms are always 15, never 8. A page the user visited from the search results is 8.
- **Passive consumption and exposure: platform-chosen content (11a) or Private communication (13):** notifications and emails that the platform sent to the user are 13: they are communication directed at the user.
- **Contextual tags and mentions (9) or communication (13, 14):** a field that records a tag or a mention is 9, even when it is part of a post. The exception is a tag or mention in a private or direct message: that is 13.
- **Private communication (13) or One-to-many communication (14):** anything broadcast is 14, even to a restricted audience: a post in a closed Facebook group, a story for "close friends", a post on a private account. 13 is for highly directed communication: direct messages and group chats.
- **Unshared content: structured data (16a) or Unshared content: free text and media (16b):** both are about content that the user created and shared with no one. 16a is the fixed, predefined fields about it, so each value has a set meaning (for example when a draft was created, or its status). 16b is the text or media itself, which you need to read or watch to know what it means.
- **One-to-many communication (14), Passive consumption and exposure: followed content (11b) or Unshared content: free text and media (16b):** 14 is free text and media that the user shared. Text and media written by someone else, from a source the user chose to see, are 11b. Text and media that the user wrote but shared with no one are 16b.

## Codebook

The labels, grouped under the three overarching categories. Only the numbered labels (1 to 5, 6a, 6b, 7 to 10, 11a, 11b, 12 to 15, 16a, 16b) are valid answers.

Most labels have one example path, with its platform. Unless marked otherwise, it was chosen as a clear case among paths that a language model assigned to this label; **no annotator has checked it**. Wrapper folders around the export are left out.

### Service-provider-related data

Data the platform records automatically about how its systems are used. These are technical and analytical records, not things the user chose to share.

#### 1. Login data

Data the platform needs to recognise the user, let them into their account securely and protect their identity: data that provides evidence of a claimed identity. Examples: usernames, email addresses and timestamps of when the account was accessed, as recorded by the platform during logging in.

- A username or email address the user filled in (in a profile or account file) is 5.
- Device and connection details are 2, even when they also help to keep logging in safe.

**Example** (TikTok): `Activity/Login History/LoginHistoryList/Date`

#### 2. Connection / device telemetry

Technical details the platform records automatically about the devices and connections used to reach it. Examples: device type, operating system, hardware, camera model, synced devices, browser information, IP addresses, the advertising ID of the phone, the mobile carrier, and the language and time zone of the device.

- A city or region that the platform works out from the IP address is 2, not 10.

**Example** (Facebook): `security_and_login_information/recognized_devices.json/recognized_devices_v2/user_agent`

#### 3. Application / third-party links

Records of outside apps or services that are connected to the user's account, and the permissions they were given. An app of the same company counts as an outside app (for example an Instagram account linked to a Facebook account).

**Example** (X): `data/connected-application.js/connectedApplication/name`

#### 4. Algorithmic and inferred profiles, usage and screen-time metrics

What the platform itself concludes or measures about the user, rather than what the user stated. Examples: interest categories assigned to the user, people the platform suggests ("People you may know"), screen-time logs and usage metrics.

**Example** (TikTok): `Ads and data/Ad Interests/AdInterestCategories`

### User-related data: semantically specified

Data about the user stored in fixed, predefined fields, so each value has a set meaning (for example a birthdate field or a list of followers). This sets it apart from free text and media, where a person decides what the content is.

#### 5. Mandatory profile fields

Basic identity details the platform requires when someone creates an account. Examples: legal name, account ID, registration date, date of birth and gender.

- Judge by the kind of field, not by whether this platform actually requires it. You cannot know for every platform and every year which fields were required; a gender field is 5 even where it is optional.
- An email address or username that the platform recorded during logging in is 1.

**Example** (Instagram): `personal_information/personal_information/personal_information.json/profile_user/string_map_data/Gender/value`

#### 6a. Extended profile: settings

Optional settings and choices the user made in predefined fields about how the account and the platform work. Examples: account settings, privacy settings (private or public profile, who can comment, who can send messages), notification preferences, and permissions such as location sharing.

- A setting about location is 6a; the location data collected is 10.

**Example** (TikTok): `App Settings/Settings/SettingsMap/Push Notification/New Likes on My Video`

#### 6b. Extended profile: optional personal information

Optional facts about the person, given in predefined form fields of the profile. Examples: address, current city, education, work, relationship status, favourite music or films, hobbies and interests.

- A city the user typed in the profile is 6b, not 10.

**Example** (Facebook): `personal_information/profile_information/profile_information.json/profile_v2/education_experiences/school_type`

#### 7. Network (ego ties)

Connections between the user and other people on the platform. Examples: friend lists, follower and following lists, friend requests (sent, received or rejected), removed friends and connection tables. Use strictly for interpersonal connections.

- Following an organization, a page or a channel is 8. Lists of accounts the user follows are 7, because the path does not tell us whether an account is a person the user knows.
- People suggested by the platform are 4. Membership of groups is 8.

**Example** (X): `data/follower.js/follower/userLink`

#### 8. Ratings and interests

Traces that show what content the user chooses and likes: lifestyle, consumer habits and cultural taste. Examples: likes, reactions, saved posts, favourites and bookmarks; following an organization, a page or a YouTube channel; membership of groups; pages visited from search results.

- The search terms themselves are 15.

**Example** (Facebook): `your_facebook_activity/pages/pages_and_profiles_you_follow.json/pages_followed_v2/data/name`

#### 9. Contextual tags and mentions

Tags and mentions attached to existing content that say who or what it relates to. Examples: photo and post tags, places tagged on posts, user mentions in comments, @username mentions in tweets.

- A tag or mention field is 9 even when it is part of a post. In a private or direct message it is 13.

**Example** (X): `data/tweets.js/tweet/entities/user_mentions/name`

#### 10. Location and GPS traces

GPS and other coordinates collected by the sensors of the device or by specific apps, such as background location tracking by a smartphone.

- An IP address, or a city worked out from it, is 2. A city typed in the profile is 6b. A place tagged on a post is 9. A location-sharing setting is 6a.

**Example** (TikTok): `Activity/Most Recent Location Data/LocationData/GpsData`

#### 11a. Passive consumption and exposure: platform-chosen content

Records of the content the platform showed the user, chosen by the platform and not by the user. The user saw this content; they did not create it and did not choose its source. Examples: YouTube watch history, TikTok recommended video feeds, suggested posts and the ads the user was shown.

- Content from pages and people the user chose to see (accounts the user follows, friends, subscribed channels) is 11b.
- If the path does not show where the content came from (for example a watch history), choose 11a.
- Notifications and emails the platform sent to the user are 13. What the user typed or searched for is 15.

**Example** (Instagram): `ads_information/ads_and_topics/videos_watched.json/impressions_history_videos_watched/string_map_data/Time/timestamp`

#### 11b. Passive consumption and exposure: followed content

*New category, added to the topology of Kmetty (2026) for this project.*

Content written or posted by other people that comes from sources the user chose: pages and people the user follows, is friends with or subscribes to, and so wants to see. Free text and media. Examples: posts by friends on the user's timeline, posts and videos from accounts the user follows, and comments by others on the user's posts.

- The difference with 11a is who chose the source: the user (11b) or the platform (11a).
- Following a person is 7 and following a page or channel is 8; the content they post that the user is shown is 11b.
- A field that records a tag or mention of the user is 9.

**Example:** none yet. No clear case was found among the sample paths.

#### 16a. Unshared content: structured data

*New category, added to the topology of Kmetty (2026) for this project.*

Fixed, predefined fields about content that the user created and shared with no one, so each value has a set meaning. Examples: the creation time and the status of a draft, and the name of a private list or collection that the user made.

- The text or media of the draft or note itself is 16b.
- Saved posts, favourites and bookmarks are 8. An account-wide privacy setting is 6a.

**Example:** none yet. No clear case was found among the sample paths.

### User-related data: semantically unspecified

Data where the platform only provides an empty container (a text field, a JSON string or an HTML block) and the user decides what goes in it. You need to read, watch or listen to it to know what it means. It covers both text and media: photos, videos and voice notes.

#### 12. Profile free text / bio

Free text the user wrote about themselves on their profile, such as a bio. Structured profile fields belong under Mandatory profile fields (5) or Extended profile (6a, 6b).

**Example** (TikTok): `Profile/Profile Information/ProfileMap/bioDescription`

#### 13. Private communication

Highly directed communication: messages and media sent to one person or to a closed group chat. Examples: direct messages, group chats, voice notes, shared media, and notifications and emails that the platform sent to the user.

- A closed group here is a group chat. A post in a closed Facebook group or a story for "close friends" is broadcast, so it is 14.

**Example** (X): `data/direct-messages.js/dmConversation/messages/messageCreate/text`

#### 14. One-to-many communication

Free text and media the user shared with an audience, broad or restricted. Examples: public status updates, posts, shared links, stories (also for "close friends"), posts in closed groups and, most of all, comments.

- Only content the user shared. Content written by others is 11b; content the user shared with no one is 16a or 16b.

**Example** (TikTok): `TikTok Live/Watch Live History/WatchLiveMap/$NUMBER/Comments/CommentContent`

#### 15. Human-machine dialogue

What the user typed to a system in their own words: search queries and conversations with AI chatbots. Unlike Passive consumption and exposure: platform-chosen content (11a), this records what the user actively asked or wrote.

- Search terms are always 15, never 8.

**Example** (TikTok): `Your Activity/Searches/SearchList/SearchTerm`

#### 16b. Unshared content: free text and media

*New category, added to the topology of Kmetty (2026) for this project.*

Text and media the user created but did not share with anyone else. Examples: drafts, posts set to "only me" and notes to self.

- Fixed fields about a draft or note, such as its creation time or status, are 16a.

**Example:** none yet. No clear case was found among the sample paths.
