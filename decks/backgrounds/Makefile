# The backgrounds cookbook (docs/authoring.md "Backgrounds"): a content slide's ground in every form, in
# every format. Its washed photo is made at build time by make_grounds.py in the livery's background,
# so a livery switch remakes it and no derived picture is committed; make site copies grounds/.
SITE_EXTRA := grounds

include ../../Make.common

$(DECKS:=.pptx) $(DECKS:=.html) $(DECKS:=.pdf): grounds/hurricane-wash.jpg
grounds/hurricane-wash.jpg: make_grounds.py images/hurricane.jpg .livery
	python3 make_grounds.py images/hurricane.jpg $@
