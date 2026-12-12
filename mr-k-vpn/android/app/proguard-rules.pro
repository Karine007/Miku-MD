# Room creates its databases (e.g. WorkManager's WorkDatabase_Impl, used by
# the Google Mobile Ads SDK) by reflection: keep their no-arg constructors.
# Without this the app crashes at launch in androidx.startup.
-keep class * extends androidx.room.RoomDatabase { <init>(); }
-keep class androidx.work.impl.WorkDatabase_Impl { *; }
-keep class androidx.work.** { *; }
